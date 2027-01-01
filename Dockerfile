# ── Govisk ExecCom — Production Dockerfile ───────────────────────────────────
# Targets Azure App Service UK South (container deploy) and Fly.io lhr.
# Build: docker build -t govisk-portal .
# Run:   docker run -p 8080:8080 --env-file .env govisk-portal
#
# v20261220c — CI/CD pipeline env-aliasing (linter fix), .vscode/settings.json,
#              deploy-azure.sh rewritten for container flow (ACR + managed identity)

FROM python:3.11-slim

# Injected by GitHub Actions: docker build --build-arg BUILD_VERSION=${{ github.sha }}
ARG BUILD_VERSION=dev

LABEL version="v20261220c"
LABEL build-date="2026-12-20"
LABEL build-version="${BUILD_VERSION}"
LABEL description="Govisk ExecCom — FCA/CASS/SM&CR intelligence portal"

WORKDIR /app

# System deps: gcc for lxml/bcrypt compilation
RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        libffi-dev \
        libssl-dev \
        curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first (layer-cached unless requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source (.tmp/ .env .git/ excluded via .dockerignore)
COPY . .

# Runtime directories:
#   /data    → Azure Files persistent volume (corpus DB + generated reports)
#   .tmp     → ephemeral fallback when /data not mounted
#   .corpus  → scraper_base.py chunk cache
#   shared   → cross-process cache (observability, rate-limit state)
RUN mkdir -p /data .tmp .corpus shared

# Non-root user — required by Azure App Service sandbox and Fly.io
RUN useradd -m -u 1001 govisk \
    && chown -R govisk:govisk /app /data
USER govisk

# Environment
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# DATA_DIR → generated reports, logs and scraper snapshots (plain file I/O) live
# here; may be a mounted Azure Files volume for persistence.
ENV DATA_DIR=/data
# CORPUS_DB_DIR → the SQLite corpus DBs (audit/intel/caucus/ai-fraud) live here.
# MUST be LOCAL disk, NOT the Azure Files (/data) SMB mount: SQLite locking is
# unreliable on network filesystems and causes "database is locked". The corpus
# is repopulated on boot, so local-ephemeral storage is correct.
ENV CORPUS_DB_DIR=/app/.corpus
ENV PORT=8080
ENV BUILD_VERSION=${BUILD_VERSION}

EXPOSE 8080

# Liveness probe: Fly.io, Azure App Service, and docker-compose health checks
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

CMD ["uvicorn", "api.gateway:app", \
     "--host", "0.0.0.0", \
     "--port", "8080", \
     "--workers", "1", \
     "--timeout-keep-alive", "75"]
