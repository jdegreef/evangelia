# Production image for the Evangelia API (same shape as Ochorus's).
FROM mirror.gcr.io/library/python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.11.32 /uv /uvx /bin/

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    HOME=/home/app

# Run as a non-root user; HOME must be writable for uv's cache.
RUN useradd --create-home --home-dir /home/app --uid 10001 app \
    && mkdir -p /app \
    && chown app:app /app
WORKDIR /app
USER app

COPY --chown=app:app pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY --chown=app:app . .
RUN uv sync --frozen --no-dev

ENV DJANGO_DEBUG=false
RUN DJANGO_SECRET_KEY=build-time-only DATABASE_URL=sqlite:///tmp/build.db uv run python manage.py collectstatic --noinput

EXPOSE 8000
# Migrations run once per deploy via render.yaml's preDeployCommand.
CMD ["sh", "-c", "uv run gunicorn config.wsgi --bind 0.0.0.0:${PORT:-8000} --workers 1 --threads 4 --keep-alive 120 --max-requests 500 --max-requests-jitter 50"]
