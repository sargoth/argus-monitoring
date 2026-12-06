import re
import socket
from dataclasses import dataclass
from ipaddress import ip_address
from urllib.parse import urlsplit, urlunsplit

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db import transaction

from incidents.services import process_incident
from monitors.models import MonitorCheck, Monitor
from monitors.validators import validate_monitoring_url, resolve_public_ips
import pycurl


def normalize_hostname(hostname: str) -> str:
    if not hostname:
        raise ValidationError("Hostname cannot be empty.")
    if "%" in hostname or not hostname.isascii():
        raise ValidationError("Invalid hostname.")

    hostname = hostname.lower()

    try:
        canonical_ip = ip_address(hostname)
        return str(canonical_ip)
    except ValueError:
        if len(hostname) > 253:
            raise ValidationError("Invalid hostname.")

        label_pattern = re.compile(r"[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?")
        labels = hostname.split(".")

        if not labels[-1].isalpha() or len(labels) < 2:
            raise ValidationError("Invalid hostname.")

        if all(label_pattern.fullmatch(l) for l in labels):
            return hostname
        raise ValidationError("Invalid hostname.")


@dataclass
class HttpCheckResult:
    is_successful: bool
    response_time_ms: int | None = None
    http_status_code: int | None = None
    error_message: str = ""


def execute_http_check(url: str) -> HttpCheckResult:
    if any(ch.isspace() or not ch.isprintable() or ch == "\\" for ch in url):
        raise ValidationError("Invalid URL.")

    validator = URLValidator(schemes=["http", "https"])
    validator(url)
    validate_monitoring_url(url)
    split_url = urlsplit(url)

    if not split_url.netloc.isascii():
        raise ValidationError("URL contains non-ASCII characters.")

    hostname_pattern = re.compile(r"[a-zA-Z0-9.-]+(?::[0-9]+)?")
    ip6_pattern = re.compile(r"\[[a-fA-F0-9:.]+\](?::[0-9]+)?")

    if not hostname_pattern.fullmatch(split_url.netloc) and not ip6_pattern.fullmatch(split_url.netloc):
        raise ValidationError("Invalid hostname or port.")

    scheme = split_url.scheme
    hostname = normalize_hostname(split_url.hostname)
    port = split_url.port
    path = split_url.path
    query_params = split_url.query

    if port is None:
        if scheme == "http":
            port = 80
        elif scheme == "https":
            port = 443

    is_literal_ip = False
    resolve_collection = []
    destination_ips = resolve_public_ips(hostname)
    selected_ip = ""

    try:
        ip_addr_obj = ip_address(hostname)
        is_literal_ip = True
        if ip_addr_obj in {ip_address(ip) for ip in destination_ips}:
            selected_ip = hostname
        else:
            raise ValidationError("Provided hostname IP does not match destination IP.")
    except ValueError:
        selected_ip = sorted(destination_ips, key=lambda x: ip_address(x).version)[0]
        resolve_collection = (
            [f"{hostname}:{port}:{selected_ip}" if ip_address(selected_ip).version == 4
             else f"{hostname}:{port}:[{selected_ip}]"]
        )

    netloc = f"{hostname}:{port}" if ':' not in hostname else f"[{hostname}]:{port}"
    components = (
        scheme,
        netloc,
        path,
        query_params,
        ""
    )
    final_url = urlunsplit(components)

    def create_socket(purpose, address):
        try:
            flag = getattr(socket, "SOCK_CLOEXEC", 0)
            normalized_socket_type = address.socktype & ~flag
            if (
                purpose != pycurl.SOCKTYPE_IPCXN
                or address.family not in (socket.AF_INET, socket.AF_INET6)
                or normalized_socket_type != socket.SOCK_STREAM
                or address.protocol != socket.IPPROTO_TCP
            ):
                return pycurl.SOCKET_BAD

            requested_ip = address.addr[0]
            if isinstance(requested_ip, bytes):
                requested_ip = requested_ip.decode("ascii")

            if (
                ip_address(requested_ip) != ip_address(selected_ip)
                or address.addr[1] != port
            ):
                return pycurl.SOCKET_BAD
            if address.family == socket.AF_INET6:
                if address.addr[3] != 0:
                    return pycurl.SOCKET_BAD

            return socket.socket(
                family=address.family,
                type=address.socktype,
                proto=address.protocol
            )
        except (ValueError, IndexError, TypeError, OSError):
            return pycurl.SOCKET_BAD

    curl = pycurl.Curl()

    try:
        curl.setopt(pycurl.URL, final_url)
        if not is_literal_ip:
            curl.setopt(pycurl.RESOLVE, resolve_collection)
        curl.setopt(pycurl.HTTPGET, True)
        curl.setopt(pycurl.CONNECTTIMEOUT, 5)
        curl.setopt(pycurl.TIMEOUT, 10)
        curl.setopt(pycurl.FOLLOWLOCATION, False)
        curl.setopt(pycurl.SSL_VERIFYPEER, True)
        curl.setopt(pycurl.SSL_VERIFYHOST, 2)
        curl.setopt(pycurl.PROXY, "")
        curl.setopt(pycurl.PROTOCOLS, pycurl.PROTO_HTTP | pycurl.PROTO_HTTPS)
        curl.setopt(pycurl.MAXFILESIZE_LARGE, 1048576)
        curl.setopt(pycurl.USERAGENT, "ArgusMonitoring/1.0")
        curl.setopt(pycurl.WRITEFUNCTION, len)
        curl.setopt(pycurl.OPENSOCKETFUNCTION, create_socket)
        try:
            curl.perform()
        except pycurl.error as e:
            return HttpCheckResult(
                is_successful=False,
                error_message=f"{e}"
            )
        status_code = curl.getinfo(pycurl.RESPONSE_CODE)
        response_time_ms = round(curl.getinfo(pycurl.STARTTRANSFER_TIME) * 1000)
        is_successful = 200 <= status_code <= 299
        return HttpCheckResult(
            is_successful=is_successful,
            response_time_ms=response_time_ms,
            http_status_code=status_code,
            error_message="" if is_successful else f"Unexpected HTTP status code: {status_code}"
        )
    finally:
        curl.close()


def execute_monitor_check(monitor: Monitor) -> MonitorCheck | None:
    if not monitor.is_enabled:
        return None

    try:
        check = execute_http_check(monitor.url)
    except ValidationError as e:
        check = HttpCheckResult(
            is_successful=False,
            error_message=" ".join(e.messages)
        )

    with transaction.atomic():
        try:
            current_monitor = Monitor.objects.select_for_update().get(pk=monitor.pk)
        except Monitor.DoesNotExist:
            return None

        if (
            not current_monitor.is_enabled
            or current_monitor.url != monitor.url
            or current_monitor.updated_at != monitor.updated_at
        ):
            return None

        monitor_check = MonitorCheck.objects.create(
            monitor=current_monitor,
            is_successful=check.is_successful,
            response_time_ms=check.response_time_ms,
            http_status_code=check.http_status_code,
            error_message=check.error_message
        )

        current_monitor.status = Monitor.Status.UP if monitor_check.is_successful else monitor.Status.DOWN
        current_monitor.save(update_fields=["status"])
        process_incident(monitor_check)

    return monitor_check
