# Dockerfile — ONE image for the whole website.
# Stage 1 builds React, stage 2 runs Django (which serves the
# React build + the API on one domain). Used by Render free tier;
# also runnable anywhere Docker runs.

# ---- Stage 1: build the React frontend ----
FROM node:22-alpine AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# ---- Stage 2: Django backend ----
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBUG=false
WORKDIR /app
COPY backend/requirements-prod.txt ./backend/
RUN pip install --no-cache-dir -r backend/requirements-prod.txt
COPY backend/ ./backend/
COPY --from=frontend /build/dist ./frontend/dist

# Collect static files (Django admin + WhiteNoise) at build time.
# No database is touched here; DB_ENGINE=sqlite only satisfies
# settings import, SECRET_KEY here is a throwaway build value.
WORKDIR /app/backend
RUN DB_ENGINE=sqlite SECRET_KEY=build-only-not-secret \
    python manage.py collectstatic --noinput

EXPOSE 8000
# On every start: apply migrations, make sure the demo accounts
# exist (seed_demo is idempotent), then serve with gunicorn.
# Render sets $PORT; local Docker defaults to 8000.
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed_demo && exec gunicorn backend.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2 --timeout 120"]
