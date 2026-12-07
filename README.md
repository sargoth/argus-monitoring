# Argus Monitoring

Argus Monitoring is a web-based uptime monitoring and incident management application. It allows users to monitor the availability of websites and HTTP API endpoints, organize monitors, review check results, schedule maintenance windows, and publish status pages.

Developed as an individual project for the **Django Advanced course at SoftUni**.

- **Live application:** [argus-monitoring.dev](https://argus-monitoring.dev/)
- **Repository:** [github.com/sargoth/argus-monitoring](https://github.com/sargoth/argus-monitoring)

## Table of Contents
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Application Structure](#application-structure)
- [Data Model](#data-model)
- [AI Assistance](#ai-assistance)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [REST API](#rest-api)
- [Background Processing](#background-processing)
- [Administration and Permissions](#administration-and-permissions)
- [Testing](#testing)
- [Production Deployment](#production-deployment)
- [Security](#security)

## Features

- **Accounts:** Registration with email activation, activation email resend, login, logout, password recovery, profile editing, and user-selectable time zones. Activation links expire after 24 hours.
- **HTTP monitoring:** Create, edit, enable, disable, and delete monitors for public HTTP/HTTPS endpoints. Enabled monitors are scheduled for checks every five minutes. Each check records its result, HTTP status code, response time (time to first byte), and error details when available.
- **Monitor organization:** Create customizable, colour-coded tags and associate them with monitors. Each account can create up to 10 monitors through the registration-protected monitor creation interface.
- **Incidents:** Automatically open an incident when a check fails and resolve it when the service recovers. Failed checks during scheduled maintenance do not open new incidents.
- **Maintenance windows:** Schedule, edit, and delete maintenance windows for selected monitors, with upcoming, ongoing, and completed states.
- **Public status pages:** Create and publish customized status pages with a unique URL, selected monitors, a description, and an optional logo. Published pages can be viewed without signing in.
- **REST API:** Authenticated, read-only monitor list and detail endpoints with owner-based access control and list pagination.
- **Administration:** Django admin with an extended user model and separate Monitoring Operators and Monitoring Auditors permission groups.
- **Frontend:** Responsive server-rendered Django templates, a consistent dark theme, Tailwind CSS, reusable partials, and custom 404 and 500 pages.

## Tech stack

| Component | Technology |
| --- | --- |
| Language | Python 3.14 |
| Backend | Django 6.1.3 |
| REST API | Django REST Framework 3.18.3 |
| Database | PostgreSQL 18 |
| Background jobs | Celery 5.7.0 (Worker and Beat) |
| Message broker | Redis 8 |
| HTTP checks | PycURL / libcurl |
| Frontend | HTML, Django Template Language, Tailwind CSS 4 |
| Image processing | Pillow |
| Email | SMTP (Brevo in production) |
| Application server | Gunicorn |
| Reverse proxy | NGINX |
| Containerization | Docker and Docker Compose |
| Deployment | AWS EC2, Cloudflare |
| Testing | Django test framework, model_bakery, unittest.mock |

Python dependencies are pinned in `requirements.txt`; frontend dependencies are defined in `package.json` and `package-lock.json`.

## Application structure

```text
argus-monitoring/
├── accounts/          # Custom user, authentication, verification, profiles
├── monitors/          # Monitors, tags, check history, REST API, Celery tasks
├── incidents/         # Incident lifecycle, views, custom template filters
├── maintenance/       # Scheduled maintenance windows
├── status_pages/      # Published status pages and logo uploads
├── config/            # Django settings, root URLs, Celery configuration
├── templates/         # Shared and application-specific HTML templates
├── frontend/          # Tailwind source stylesheet
├── static/            # Static assets and compiled CSS
├── docker/nginx/      # NGINX configuration
├── Dockerfile         # Multi-stage application image
├── compose.yaml       # Six-service Docker Compose configuration
├── requirements.txt   # Python dependencies
├── package.json       # Frontend dependencies and build commands
├── .env.example       # Environment configuration template
└── manage.py
```

### Data model

The project contains seven application models across five Django apps: `User`, `Monitor`, `Tag`, `MonitorCheck`, `Incident`, `MaintenanceWindow`, and `StatusPage`.

- A user owns monitors, tags, maintenance windows, and status pages.
- A monitor has many check results and incidents.
- Monitors and tags have a many-to-many relationship.
- Maintenance windows and monitors have a many-to-many relationship.
- Status pages and monitors have a many-to-many relationship.

The database uses foreign keys, uniqueness constraints, and check constraints where appropriate. Access to private resources is scoped to the authenticated owner.

## AI Assistance
Codex was used to generate the HTML, and CSS for the frontend. ChatGPT was used to generate parts of this readme file.

## Getting started

The repository includes both a Docker Compose setup and a conventional local development setup. Docker Compose is the recommended option for running the complete stack.

### 1. Clone the repository

```bash
git clone https://github.com/sargoth/argus-monitoring.git
cd argus-monitoring
cp .env.example .env
```

### 2. Configure the environment

The `.env` file is excluded from version control. The following example is for local development and contains no production credentials.

Generate a unique Django secret key, for example:

```bash
python3 -c "import secrets; print(secrets.token_hex(64))"
```

Example `.env`:

```dotenv
DJANGO_SECRET_KEY=replace-with-your-generated-secret-key
DJANGO_DEBUG=True
DJANGO_ENV=development
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=argus_monitoring
DB_USER=argus
DB_PASSWORD=replace-with-your-local-db-password
DB_HOST=127.0.0.1
DB_PORT=5432

EMAIL_HOST=127.0.0.1
EMAIL_PORT=1025
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
EMAIL_USE_TLS=False
EMAIL_TIMEOUT=10
DEFAULT_FROM_EMAIL=argus@example.com

CELERY_BROKER_URL=redis://127.0.0.1:6379/0
```

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Unique secret for signing and Django security features |
| `DJANGO_DEBUG` | Enable debugging only for local development |
| `DJANGO_ENV` | `development` or `production` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hostnames, without schemes or ports |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | PostgreSQL database name and credentials |
| `DB_HOST`, `DB_PORT` | PostgreSQL connection address and port |
| `EMAIL_HOST`, `EMAIL_PORT` | SMTP server address and port |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP credentials, if required by the server |
| `EMAIL_USE_TLS` | Enable SMTP STARTTLS when required |
| `EMAIL_TIMEOUT` | SMTP connection timeout in seconds |
| `DEFAULT_FROM_EMAIL` | Sender email address |
| `CELERY_BROKER_URL` | Redis connection URL for Celery |

For actual email delivery, replace the example SMTP configuration with your own provider's settings and a verified sender address. A local SMTP capture server can instead be used to test registration and password recovery without sending real email.

### 3. Run with Docker Compose (recommended)

Prerequisites: Docker Engine or Docker Desktop and the Docker Compose plugin. The repository's default Compose/NGINX configuration exposes the application over HTTP on loopback port `8081`, for local use only. Keep `DJANGO_ENV=development` for this setup.

The compiled Tailwind stylesheet is included in the repository. If you have changed the templates or CSS source, rebuild it first using Node.js and npm:

```bash
npm ci
npm run build
```

Build the application image and initialize the infrastructure:

```bash
docker compose build web
docker compose up -d db redis
docker compose ps
```

Wait until PostgreSQL and Redis are healthy. If you want to test email locally without SMTP credentials, the following optional example uses Mailpit on the Compose network (assuming the default project directory name):

```bash
docker run -d --rm --name argus-mailpit \
  --network argus-monitoring_default \
  -p 127.0.0.1:8025:8025 axllent/mailpit
```

For this option, set `EMAIL_HOST=argus-mailpit` in `.env`, keeping port `1025`, TLS disabled, and the username/password empty. Captured emails are visible at <http://localhost:8025/>. If using a real SMTP provider instead, use that provider's configuration and skip Mailpit.

Initialize the database and shared static volume, then start the stack:

```bash
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py collectstatic --noinput
docker compose up -d
docker compose ps
```

Compose overrides `DB_HOST` and `CELERY_BROKER_URL` to use its internal service names automatically.

Open <http://localhost:8081/>. Create an account and activate it using the received email, or create a local administrator:

```bash
docker compose exec web python manage.py createsuperuser
```

The administrator can sign in at <http://localhost:8081/admin/>. No default administrator credentials are included in the repository.

Stop the stack with `docker compose down` (stop the optional Mailpit container first with `docker stop argus-mailpit`). Named volumes are retained by default. Do not use `docker compose down -v` unless you intend to delete local persistent data.

### 4. Alternative: run without containerizing Django

Prerequisites: Python 3.14, PostgreSQL, Redis, Node.js/npm (for CSS rebuilding), and an SMTP provider or local SMTP capture server. PycURL may require libcurl and OpenSSL development libraries on platforms where a compatible wheel is unavailable.

Create a PostgreSQL database and user matching `.env`. The database user needs permission to create a test database when running the automated tests. Start PostgreSQL and Redis before continuing. For the sample `.env`, run a local SMTP capture server on port `1025` or supply working SMTP settings.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

npm ci
npm run build

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

On Windows, activate the virtual environment using `.venv\Scripts\activate` (Command Prompt) or `.venv\Scripts\Activate.ps1` (PowerShell).

Open <http://localhost:8000/>. In two separate terminals, with the virtual environment activated, start the background processes:

```bash
celery -A config worker --loglevel=info
```

```bash
celery -A config beat --loglevel=info
```

Run only one Beat scheduler for a given deployment. For live Tailwind rebuilding during frontend development, use `npm run dev` in another terminal. Native Celery operation is intended for macOS/Linux; Docker is preferable on Windows.

## Usage

1. Register an account and follow the activation link in your email.
2. Log in and create a monitor for a publicly accessible HTTP or HTTPS endpoint, such as `https://example.com/`.
3. Enable the monitor and allow the background scheduler to dispatch a check. Review the result on its detail page.
4. Organize monitors with tags, review incidents, and schedule maintenance when needed.
5. Create a status page, select your monitors, and publish it to share its public URL.

An account created through Django admin does not require the public registration verification process. Activation email resend is available from the login page for pending accounts.

## REST API

The API uses Django REST Framework with session authentication and `IsAuthenticated` permissions. Log in through the web application and open the endpoints in the same browser session to use the browsable API.

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/monitors/` | List monitors owned by the authenticated user |
| GET | `/api/monitors/<id>/` | Retrieve an individual monitor owned by the authenticated user |

The list endpoint uses page-number pagination, with 10 results per page by default and a maximum configurable page size of 100 via the `page_size` query parameter.

The serializer exposes `id`, `name`, `url`, `status`, `is_enabled`, `created_at`, and `updated_at`. The endpoints are read-only; monitors are managed through the web interface.

## Background processing

Celery Beat dispatches a scheduling task every 60 seconds. The task finds enabled monitors whose next check is due, updates their schedule, and enqueues individual checks through Redis. Celery Worker executes the checks, stores the results in PostgreSQL, and updates the incident lifecycle.

Checks are scheduled at five-minute intervals. Database transactions, row locks, and a time-limited check lease help prevent overlapping checks. The HTTP client uses connection and request timeouts, validates certificates, and does not follow redirects. A successful response is an HTTP 2xx response.

## Administration and permissions

The custom user model extends Django's `AbstractUser` with display name, time zone, email, and email verification state. The migration `accounts/0006_create_monitoring_auditors_and_operators.py` initializes two groups:

| Group | Permissions |
| --- | --- |
| Monitoring Auditors | Read-only access to monitors, tags, check results, incidents, status pages, and maintenance windows |
| Monitoring Operators | Auditor permissions plus creation and modification of monitors and tags |

To demonstrate these roles in Django admin, create staff users and assign the appropriate group. These are administrative model permissions, separate from owner-based access control in the normal application.

## Testing

Run the full test suite in the local development environment:

```bash
python manage.py test
```

Or with the local Docker Compose setup:

```bash
docker compose run --rm web python manage.py test
```

The test runner creates a separate test database and removes it afterward. The tests use the in-memory email backend and mocked email delivery failures rather than contacting the production SMTP service.

The latest reported local test run before final frontend adjustments completed **63 tests successfully**, including URL validation, access control, monitor quotas, concurrent monitor creation, and account email verification. Simulated SMTP failures deliberately produce log tracebacks in the test output.

## Production deployment

The live application uses a single ARM64 AWS EC2 instance running Ubuntu Server 24.04 LTS in the Stockholm region. Docker Compose runs six services:

```mermaid
flowchart TD
    Browser[Browser] --> CF[Cloudflare]
    CF --> NGINX[NGINX]
    NGINX --> Web[Gunicorn / Django]
    NGINX --> Assets[Static and media volumes]
    Web --> Assets
    Web --> DB[(PostgreSQL)]
    Web --> SMTP[Brevo SMTP]
    Beat[Celery Beat] --> Redis[(Redis)]
    Redis --> Worker[Celery Worker]
    Worker --> DB
    Worker --> Target[Public HTTP / HTTPS endpoints]
    Beat --> DB
```

The same application image is used by Gunicorn, Celery Worker, and Celery Beat. Persistent Docker volumes hold the PostgreSQL data, static files, uploaded media, and Beat scheduler state.

The repository's default Compose and NGINX files are designed for local HTTP testing. The production host has deployment-specific changes to these two files to publish HTTPS on port 443, mount the Cloudflare Origin CA certificate and private key read-only from outside the repository, and configure NGINX TLS. The origin private key and production `.env` must never be committed.

Production configuration uses `DJANGO_ENV=production`, `DJANGO_DEBUG=False`, and the actual domain in `DJANGO_ALLOWED_HOSTS`, along with separate database, signing, and SMTP credentials. Cloudflare uses Full (strict) encryption, and the origin's HTTPS access is restricted to Cloudflare source ranges. PostgreSQL, Redis, and Gunicorn are not published directly to the internet.

After preparing the production configuration and ensuring the database and Redis are healthy, the deployment sequence is:

```bash
docker compose build web
docker compose run --rm --pull never web python manage.py migrate
docker compose run --rm --pull never web python manage.py collectstatic --noinput
docker compose up -d --pull never
```

Required service images must already be available (pull them beforehand on a fresh host). For an existing deployment, back up persistent data before applying migrations and recreate the application services using the newly built image. Reload NGINX after replacing the web container. Verify service status, HTTPS, authentication, email delivery, scheduled monitoring, and published status pages after each release.

## Security

- Django authentication, password validation, CSRF protection, secure production cookies, HTTPS enforcement, and environment-based secret management.
- Ownership checks on private views, related form choices, and REST API querysets.
- Signed, time-limited activation links; unverified accounts cannot sign in. Previously activated and administratively disabled accounts cannot be reactivated using old verification links in the normal verification flow.
- A per-account monitor quota with transactional locking to prevent concurrent creation requests from exceeding the limit through the user-facing creation view.
- Application-level SSRF mitigations: HTTP/HTTPS only, standard scheme-specific ports, public IP validation, DNS resolution and IP pinning, connection destination checks, no proxy use or redirects, and HTTP timeouts.
- Image type and size validation and image re-encoding for status page logos.
- Cloudflare authentication endpoint rate limiting and restricted origin access; IMDSv2 is required on EC2.

These measures reduce common risks but do not constitute a comprehensive security audit. Network-level outbound SSRF filtering, more extensive abuse prevention, monitoring analytics and longer-term operational hardening remain potential future improvements.
