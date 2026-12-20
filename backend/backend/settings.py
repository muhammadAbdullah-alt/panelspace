# settings.py — main settings of the Django project

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Built React app (frontend/dist). In production Django serves it
# itself, so the whole website is ONE deployment / one domain.
# Locally with Vite (port 5173) this folder may not exist — fine.
FRONTEND_DIST = Path(
    os.environ.get('FRONTEND_DIST', BASE_DIR.parent / 'frontend' / 'dist')
)


def env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ('1', 'true', 'yes', 'on')


def env_list(name, default):
    value = os.environ.get(name, '')
    items = [item.strip() for item in value.split(',') if item.strip()]
    return items or list(default)


# Local XAMPP run keeps working with no environment variables.
# Production (Render) sets SECRET_KEY / DEBUG / ALLOWED_HOSTS.
SECRET_KEY = os.environ.get(
    'SECRET_KEY', 'django-insecure-change-this-in-production'
)
DEBUG = env_bool('DEBUG', default=True)
if not DEBUG and SECRET_KEY.startswith('django-insecure-'):
    # Fail closed: never run production with the public dev key.
    raise RuntimeError('SECRET_KEY environment variable is required in production.')
ALLOWED_HOSTS = env_list('ALLOWED_HOSTS', ['localhost', '127.0.0.1'])
# Render tells the app its public hostname in this variable.
RENDER_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_HOSTNAME and RENDER_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(RENDER_HOSTNAME)
# Vercel tells the app its deployment + production hostnames.
VERCEL_HOSTNAMES = [
    os.environ.get('VERCEL_URL'),
    os.environ.get('VERCEL_PROJECT_PRODUCTION_URL'),
]
for _host in VERCEL_HOSTNAMES:
    if _host and _host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_host)

# Apps used in this project.
# 'corsheaders'  -> lets React (different port) talk to Django
# 'rest_framework' -> Django REST Framework, for making APIs
# 'accounts'     -> our own app for register / login
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',
    'rest_framework',
    'rest_framework.authtoken',  # login tokens for React
    'accounts',
]

# CorsMiddleware must stay FIRST, otherwise the browser blocks React.
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    # WhiteNoise serves static files (admin CSS, React assets)
    # from Django itself — no separate static server needed.
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [FRONTEND_DIST] if FRONTEND_DIST.exists() else [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'backend.wsgi.application'

# Database: MySQL from XAMPP.
# 1. Start Apache + MySQL in XAMPP.
# 2. Open localhost/phpmyadmin and create a database named: fullstack
# Normal run: MySQL from XAMPP (database "fullstack", see phpMyAdmin).
# If XAMPP is off and you only want to test, run with DB_ENGINE=sqlite
# and Django uses a local db.sqlite3 file instead. Same code either way.
# Production sets DATABASE_URL (Neon/Render Postgres). Local run uses
# XAMPP MySQL, or DB_ENGINE=sqlite for a quick test. Same code.
if os.environ.get('DATABASE_URL'):
    import dj_database_url

    # On Vercel (serverless) do not hold connections open between
    # requests; Neon's pooled DATABASE_URL does the pooling.
    # DISABLE_SERVER_SIDE_CURSORS is required with PgBouncer
    # transaction pooling (Neon's pooled endpoint).
    _db = dj_database_url.config(
        conn_max_age=0 if os.environ.get('VERCEL') else 600,
        conn_health_checks=True,
    )
    _db['DISABLE_SERVER_SIDE_CURSORS'] = True
    DATABASES = {'default': _db}
elif os.environ.get('DB_ENGINE') == 'sqlite':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': os.environ.get('DB_NAME', 'fullstack'),
            'USER': os.environ.get('DB_USER', 'root'),
            'PASSWORD': os.environ.get('DB_PASSWORD', ''),
            'HOST': os.environ.get('DB_HOST', 'localhost'),
            'PORT': os.environ.get('DB_PORT', '3306'),
        }
    }

# Password rules (minimum length, not too common, etc.)
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'
    },
}
# Serve the React build's files (assets/, favicon) at the site root.
if FRONTEND_DIST.exists():
    WHITENOISE_ROOT = FRONTEND_DIST
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Origins allowed to POST forms to Django admin (production domain).
CSRF_TRUSTED_ORIGINS = env_list('CSRF_TRUSTED_ORIGINS', [])
if RENDER_HOSTNAME:
    CSRF_TRUSTED_ORIGINS.append(f'https://{RENDER_HOSTNAME}')
for _host in VERCEL_HOSTNAMES:
    if _host:
        CSRF_TRUSTED_ORIGINS.append(f'https://{_host}')

# In production React is same-origin, so CORS is only for local
# Vite dev (port 5173) calling Django (port 8000) directly.
CORS_ALLOWED_ORIGINS = env_list(
    'CORS_ALLOWED_ORIGINS',
    ['http://localhost:5173', 'http://127.0.0.1:5173'],
)

# Behind Render's HTTPS proxy, and secure cookies in production.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SESSION_COOKIE_SECURE = env_bool('SECURE_COOKIES', default=not DEBUG)
CSRF_COOKIE_SECURE = SESSION_COOKIE_SECURE

# React proves who is logged in with a token header:
#   Authorization: Token <token from /api/login/>
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
    # Rate limits: slows password guessing and contact/register spam.
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '30/min',
        'user': '120/min',
    },
}

# --- Old XAMPP compatibility ---
# Your XAMPP has MariaDB 10.4, but new Django asks for 10.11+.
# These 2 lines tell Django to allow your MariaDB version.
# (Long term, updating XAMPP removes the need for this.)
if not os.environ.get('DATABASE_URL') and os.environ.get('DB_ENGINE') != 'sqlite':
    from django.db.backends.mysql.features import DatabaseFeatures

    DatabaseFeatures.minimum_database_version = (10, 4)
    DatabaseFeatures.can_return_columns_from_insert = False
