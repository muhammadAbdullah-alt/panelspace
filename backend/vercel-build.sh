#!/bin/sh
# Vercel backend build step (see [tool.vercel.scripts] in
# pyproject.toml). Production only: apply migrations and seed the
# demo accounts, over Neon's direct (unpooled) connection.
# seed_demo refuses to run in production unless the
# DEMO_*_PASSWORD environment variables are set, so a missing
# secret fails the build instead of creating a guessable login.
set -e
if [ "$VERCEL_ENV" = "production" ]; then
  DATABASE_URL="${DATABASE_URL_UNPOOLED:-$DATABASE_URL}" \
    python manage.py migrate --noinput
  DATABASE_URL="${DATABASE_URL_UNPOOLED:-$DATABASE_URL}" \
    python manage.py seed_demo
else
  echo "Not a production deploy (VERCEL_ENV=$VERCEL_ENV): skipping migrate/seed."
fi
