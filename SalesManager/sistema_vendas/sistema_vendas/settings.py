from pathlib import Path
from decouple import config, Csv
import os
import secrets
import dj_database_url


BASE_DIR = Path(__file__).resolve().parent.parent


# =========================================================
# SECURITY
# =========================================================

SECRET_KEY = config(
    'SECRET_KEY',
    default=secrets.token_urlsafe(50)
)

DEBUG = config(
    'DEBUG',
    default=False,
    cast=bool
)


# =========================================================
# ALLOWED HOSTS
# =========================================================

ALLOWED_HOSTS = config(
    'ALLOWED_HOSTS',
    default='127.0.0.1,localhost',
    cast=Csv()
)

for host in ('.onrender.com', 'salasmanager.onrender.com'):
    if host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(host)


# =========================================================
# APPLICATIONS
# =========================================================

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',

    'sales',
]


# =========================================================
# MIDDLEWARE
# =========================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# =========================================================
# URL / WSGI
# =========================================================

ROOT_URLCONF = 'sistema_vendas.urls'

WSGI_APPLICATION = 'sistema_vendas.wsgi.application'


# =========================================================
# TEMPLATES
# =========================================================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            os.path.join(BASE_DIR, 'templates')
        ],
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


# =========================================================
# DATABASE — Supabase OBRIGATÓRIO (sem fallback SQLite)
# =========================================================
#
# A env var DATABASE_URL é OBRIGATÓRIA. Formatos aceitos:
#
#   CONEXÃO DIRETA (IPv6):
#   postgresql://postgres:<SENHA>@db.tdjvokibailegvibwgur.supabase.co:5432/postgres?sslmode=require
#
#   SESSION POOLER (IPv4 — use se a direta der timeout no Render):
#   postgresql://postgres.tdjvokibailegvibwgur:<SENHA>@aws-0-us-west-2.pooler.supabase.com:5432/postgres?sslmode=require
#
#   TRANSACTION POOLER (IPv4):
#   postgresql://postgres.tdjvokibailegvibwgur:<SENHA>@aws-0-us-west-2.pooler.supabase.com:6543/postgres?sslmode=require
#
# Regras:
#   - Conexão direta (db.<ref>.supabase.co): conn_max_age=600 OK
#   - Session pooler (porta 5432 no pooler): conn_max_age=0
#   - Transaction pooler (porta 6543): conn_max_age=0 OBRIGATÓRIO
#   - sslmode=require sempre
#
# =========================================================

DATABASE_URL = config('DATABASE_URL', default=None)

if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL não configurada. "
        "Defina a env var no Render apontando para o Supabase."
    )

if not DATABASE_URL.startswith(('postgres://', 'postgresql://')):
    raise RuntimeError(
        f"DATABASE_URL inválida (precisa ser postgres:// ou postgresql://). "
        f"Valor atual começa com: {DATABASE_URL[:20]!r}"
    )

# Detecta se é pooler para escolher conn_max_age correto
_IS_POOLER = '.pooler.supabase.com' in DATABASE_URL
_IS_TRANSACTION_POOLER = _IS_POOLER and ':6543' in DATABASE_URL

DATABASES = {
    'default': dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=0 if (_IS_POOLER or _IS_TRANSACTION_POOLER) else 600,
        conn_health_checks=True,
    )
}

DATABASES['default'].setdefault('OPTIONS', {})
DATABASES['default']['OPTIONS']['sslmode'] = 'require'

# Transaction pooler (6543) não suporta prepared statements no psycopg3.
# Se um dia migrar de psycopg2 para psycopg3, descomente:
# if _IS_TRANSACTION_POOLER:
#     DATABASES['default']['OPTIONS']['prepare_threshold'] = None


# =========================================================
# CUSTOM USER MODEL
# =========================================================

AUTH_USER_MODEL = 'sales.UsuarioCustomizado'


# =========================================================
# LOGIN / LOGOUT
# =========================================================

LOGIN_REDIRECT_URL = '/dashboard/'
LOGIN_URL = '/'
LOGOUT_REDIRECT_URL = '/'


# =========================================================
# PASSWORD VALIDATION
# =========================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME':
        'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# =========================================================
# AUTHENTICATION
# =========================================================

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
]


# =========================================================
# E-MAIL
# =========================================================

if DEBUG:

    EMAIL_BACKEND = (
        'django.core.mail.backends.console.EmailBackend'
    )

else:

    EMAIL_BACKEND = (
        'django.core.mail.backends.smtp.EmailBackend'
    )

    EMAIL_HOST = config(
        'EMAIL_HOST',
        default='smtp.gmail.com'
    )

    EMAIL_PORT = config(
        'EMAIL_PORT',
        default=587,
        cast=int
    )

    EMAIL_USE_TLS = config(
        'EMAIL_USE_TLS',
        default=True,
        cast=bool
    )

    EMAIL_HOST_USER = config(
        'EMAIL_HOST_USER',
        default=''
    )

    EMAIL_HOST_PASSWORD = config(
        'EMAIL_HOST_PASSWORD',
        default=''
    )

    DEFAULT_FROM_EMAIL = config(
        'DEFAULT_FROM_EMAIL',
        default=EMAIL_HOST_USER
    )


# =========================================================
# INTERNATIONALIZATION
# =========================================================

LANGUAGE_CODE = 'pt-br'

TIME_ZONE = 'America/Sao_Paulo'

USE_I18N = True
USE_TZ = True


# =========================================================
# STATIC FILES
# =========================================================

STATIC_URL = '/static/'

STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),
]

STATIC_ROOT = os.path.join(
    BASE_DIR,
    'staticfiles'
)

# Django 5.x: STORAGES substitui STATICFILES_STORAGE (deprecado)
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}


# =========================================================
# DEFAULT PRIMARY KEY
# =========================================================

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# =========================================================
# SESSION
# =========================================================

SESSION_COOKIE_AGE = 2409600

SESSION_SAVE_EVERY_REQUEST = True

SESSION_COOKIE_SECURE = not DEBUG

SESSION_COOKIE_HTTPONLY = True


# =========================================================
# CSRF
# =========================================================

CSRF_TRUSTED_ORIGINS = [
    'https://salasmanager.onrender.com',
    'https://*.onrender.com',

    'http://localhost:8000',
    'http://127.0.0.1:8000',
]

CSRF_COOKIE_SECURE = not DEBUG

CSRF_COOKIE_HTTPONLY = True

CSRF_USE_SESSIONS = False


# =========================================================
# RENDER / HTTPS
# =========================================================

SECURE_PROXY_SSL_HEADER = (
    'HTTP_X_FORWARDED_PROTO',
    'https'
)


# =========================================================
# SECURITY HEADERS
# =========================================================

if not DEBUG:

    SECURE_SSL_REDIRECT = True

    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_BROWSER_XSS_FILTER = True


# =========================================================
# WHITE NOISE
# =========================================================

WHITENOISE_USE_FINDERS = True


# =========================================================
# LOGGING
# =========================================================

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {'class': 'logging.StreamHandler'},
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django.request': {
            'handlers': ['console'],
            'level': 'ERROR',
            'propagate': False,
        },
        'django.db.backends': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
    },
}
