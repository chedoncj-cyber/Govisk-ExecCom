# ── Govisk ExecCom — Production Dockerfile ───────────────────────────────────
# Targets Azure App Service UK South (container deploy) and Fly.io lhr.
# Build: docker build -t govisk-portal .
# Run:   docker run -p 8080:8080 --env-file .env govisk-portal
#
# v20261220a — adds DATA_DIR, corpus scraper support, PYTHONDONTWRITEBYTECODE

FROM python:3.11-slim

LABEL version="v20261220a"
LABEL build-date="2026-12-20"
LABEL description="Govisk ExecCom — FCA/CASS/SM&CR intelligence portal"

WORKDIR /app

# System deps: gcc for lxml/bcrypt compilation
RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        libffi-dev \
        libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first (layer-cached unless requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source (venv/ excluded via .dockerignore)
COPY . .

# Runtime directories
# /data  → Azure Files persistent volume mount (overrides .tmp fallback)
# .tmp   → ephemeral local fallback when /data is not mounted
# shared → cross-process cache dir
RUN mkdir -p /data .tmp shared

# Non-root user — security hardening for Azure App Service and Fly.io
RUN useradd -m -u 1001 govisk \
    && chown -R govisk:govisk /app /data
USER govisk

# Environment
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# DATA_DIR tells intel_corpus_db.py and scraper_base.py to use the mounted volume.
# Azure App Service: set this to /home (always writable) if Azure Files is not configured.
ENV DATA_DIR=/data
ENV PORT=8080

EXPOSE 8080

# Liveness probe used by Fly.io, Azure App Service, and Docker health checks
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"

CMD ["uvicorn", "api.gateway:app", \
     "--host", "0.0.0.0", \
     "--port", "8080", \
     "--workers", "1", \
     "--timeout-keep-alive", "75"]
