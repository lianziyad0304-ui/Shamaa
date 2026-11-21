# syntax=docker/dockerfile:1

# ---------- Stage 1: build the virtualenv with all dependencies ----------
ARG PYTHON_VERSION=3.12
FROM python:${PYTHON_VERSION}-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy only the dependency list first so this layer is cached
# until requirements.txt actually changes.
COPY requirements.txt .
RUN pip install -r requirements.txt


# ---------- Stage 2: small runtime image ----------
FROM python:${PYTHON_VERSION}-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    SHAMAA_DB=/data/shamaa.db

# Run as a normal user, never as root. /data holds the SQLite journal.
RUN useradd --create-home --uid 10001 shamaa \
    && mkdir /data \
    && chown shamaa:shamaa /data

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY --chown=shamaa:shamaa app.py ./
COPY --chown=shamaa:shamaa shamaa ./shamaa
COPY --chown=shamaa:shamaa templates ./templates
COPY --chown=shamaa:shamaa static ./static

USER shamaa
EXPOSE 5000
VOLUME ["/data"]

# The slim image has no curl, so the check uses Python itself.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3).status == 200 else 1)"

# gunicorn instead of the Flask dev server; 0.0.0.0 so the port is reachable
# from outside the container. One worker: SQLite is a single-writer file.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "app:create_app()"]
