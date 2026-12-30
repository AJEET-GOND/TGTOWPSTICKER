FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=8000

WORKDIR /app

# Install runtime dependencies required by the bot:
# - webp: provides `webpmux` (used to wrap static stickers as animated WebP)
# - postgresql-client: provides `pg_dump` (used for scheduled backups and /getdb)
# - libcairo2: runtime library for sticker rendering
# Build tools are installed only during pip install and removed afterwards to keep the image small.
RUN apt-get update && apt-get install -y --no-install-recommends \
    webp \
    postgresql-client \
    libcairo2 \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    pkg-config \
    libcairo2-dev \
    python3-dev \
    && pip install -r requirements.txt \
    && apt-get purge -y --auto-remove gcc g++ pkg-config libcairo2-dev python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY src ./src
COPY assets ./assets

# Run as a non-root user and prepare writable storage directories
RUN useradd --create-home --shell /usr/sbin/nologin appuser \
    && mkdir -p storage/data storage/temp storage/output storage/logs \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["python", "-m", "src.main"]
