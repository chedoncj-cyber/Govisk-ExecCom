# ── Govisk ExecCom — Production Dockerfile ───────────────────────────────────
# Targets Fly.io (lhr — London) but works on any container host.
# Build: docker build -t govisk-portal .
# Run:   docker run -p 8080:8080 --env-file .env govisk-portal

FROM python:3.11-slim

WORKDIR /app

# System deps needed for lxml / bcrypt compilation
RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        libffi-dev \
        libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first (layer-cached unless requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# Runtime directories (overridden by mounted volume on Fly/Azure)
RUN mkdir -p /data .tmp shared

# Non-root user for security hardening
RUN useradd -m -u 1001 govisk \
    && chown -R govisk:govisk /app /data
USER govisk

EXPOSE 8080

# Liveness probe used by Fly.io and Docker health checks
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"

CMD ["uvicorn", "api.gateway:app", \
     "--host", "0.0.0.0", \
     "--port", "8080", \
     "--workers", "1", \
     "--timeout-keep-alive", "75"]
