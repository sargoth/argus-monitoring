#Stage 1: Prepare venv and install build dependencies
FROM python:3.14-slim AS build
WORKDIR /app
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential libcurl4-openssl-dev && \
    rm -rf /var/lib/apt/lists/*
ENV PYCURL_SSL_LIBRARY=openssl
ENV VIRTUAL_ENV=/opt/venv
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
RUN python3 -m venv $VIRTUAL_ENV
COPY requirements.txt .
RUN python3 -m pip install --no-cache-dir -r requirements.txt

#Stage 2: Copy project files and install runtime dependencies
FROM python:3.14-slim AS runtime
WORKDIR /app
RUN apt-get update && \
    apt-get install -y --no-install-recommends ca-certificates && \
    rm -rf /var/lib/apt/lists/*
COPY --from=build /opt/venv /opt/venv
ENV VIRTUAL_ENV=/opt/venv
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
RUN groupadd -g 1001 argus && useradd -u 1001 -g argus -m argus
RUN mkdir -p /var/lib/celery /app/staticfiles /app/media && \
    chown argus:argus /var/lib/celery /app/staticfiles /app/media
COPY --chown=argus:argus . .
USER argus
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "config.wsgi:application"]