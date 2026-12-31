"""Django settings for the Evangelia API.

Environment:
  DJANGO_DEBUG          "true" for local work: SQLite, permissive CORS
  DJANGO_SECRET_KEY     required when DEBUG is off
  DATABASE_URL          Render Postgres connection string (required when DEBUG is off)
  DJANGO_ALLOWED_HOSTS  comma-separated, e.g. api.evangelia.life
  CORS_ALLOWED_ORIGINS  comma-separated, e.g. https://evangelia.life
  OWB_API_URL           Open Word Bible's API, which owns sign-in (default https://api.openwordbible.org)
  OWB_API_KEY           Evangelia's key for Open Word Bible's API (X-OWB-Key)
  ADMIN_EMAILS          comma-separated Open Word Bible accounts allowed to edit content
  SITE_URL              the public site (default https://evangelia.life)
  SENTRY_DSN            optional error monitoring
  SITE_URL              the public site, for links in emails (default https://evangelia.life)
  ANTHROPIC_API_KEY     turns on Ask Evangelia (docs/ask.md); without it the feature is hidden
  ASK_MODEL, ASK_DAILY_LIMIT, ASK_MONTHLY_BUDGET_USD  its model and spending limits
  API_URL               this API's public URL, for one-click unsubscribe (default https://api.evangelia.life)
  EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD
                        SMTP for the weekly email (docs/email.md); without EMAIL_HOST,
                        signups are closed (in DEBUG, mail is printed to the console)
  DEFAULT_FROM_EMAIL    e.g. "Evangelia <hello@evangelia.life>"
"""

import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env_list(name, default=""):
    return [v.strip() for v in os.environ.get(name, default).split(",") if v.strip()]


DEBUG = os.environ.get("DJANGO_DEBUG", "false").lower() == "true"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or ("dev-only" if DEBUG else None)
if not SECRET_KEY:
    raise RuntimeError("DJANGO_SECRET_KEY is required when DJANGO_DEBUG is off")

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS") + (
    ["localhost", "127.0.0.1"] if DEBUG else []
)
if host := os.environ.get("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(host)

INSTALLED_APPS = [
    "editorial",  # before admin: its login page points to Open Word Bible sign-in
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
    "corsheaders",
    "rest_framework",
    "common",
    "accounts",
    "content",
    "apologetics",
    "learn",
    "scripture",
    "search",
    "newsletter",
    "share",
    "feedback",
    "connect",
    "prayer",
    "ask",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "editorial.context.editor_url",
            ]
        },
    }
]

if os.environ.get("DATABASE_URL"):
    DATABASES = {
        "default": dj_database_url.config(conn_max_age=60, conn_health_checks=True)
    }
elif DEBUG:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    raise RuntimeError("DATABASE_URL is required when DJANGO_DEBUG is off")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LANGUAGE_CODE = "en"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

# Languages content can be written in. Each article, guide or story is one row
# per language sharing a slug; there is no fallback to English.
CONTENT_LANGUAGES = [
    "en",
    "es",
    "pt",
    "fr",
    "id",
    "sw",
    "hi",
    "zh",
    "ar",
    "fa",
    "tl",
    "ko",
    "ru",
    "ja",
]

# The site's build prerenders pages by calling the API from SvelteKit, whose
# fetch applies browser CORS rules from this made-up origin.
CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS") + ["http://sveltekit-prerender"]
if DEBUG:
    CORS_ALLOWED_ORIGINS += ["http://localhost:5173", "http://localhost:4173"]
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "accounts.authentication.OwbTokenAuthentication"
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "UNAUTHENTICATED_USER": "django.contrib.auth.models.AnonymousUser",
    # Per reader (by address): searches, email signups, testimony submissions
    # and "I prayed" presses.
    "DEFAULT_THROTTLE_RATES": {
        "search": "60/min",
        "newsletter": "10/hour",
        "testimony_submissions": "5/hour",
        "testimony_responses": "60/hour",
        "feedback": "10/hour",
        "connect": "5/hour",
        "reader_questions": "5/hour",
        "lesson_checks": "120/hour",
        "prayer_requests": "5/hour",
        "prayed": "120/hour",
        # Ask Evangelia costs money per question (ask/assistant.py).
        "ask_burst": "6/min",
        "ask_daily": "40/day",
    },
    # Render's proxy adds the client's address to X-Forwarded-For.
    "NUM_PROXIES": 1,
}

SITE_URL = os.environ.get("SITE_URL", "https://evangelia.life").rstrip("/")
API_URL = os.environ.get("API_URL", "https://api.evangelia.life").rstrip("/")

# The weekly email (newsletter app, docs/email.md). Any SMTP service works.
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
if EMAIL_HOST:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
    EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
    EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
    # As Open Word Bible: port 465 is SSL, any other port STARTTLS.
    EMAIL_USE_SSL = EMAIL_PORT == 465
    EMAIL_USE_TLS = not EMAIL_USE_SSL
    EMAIL_TIMEOUT = 20
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = os.environ.get(
    "DEFAULT_FROM_EMAIL", "Evangelia <hello@evangelia.life>"
)
# Signups are open once mail can actually be sent.
NEWSLETTER_OPEN = bool(EMAIL_HOST) or DEBUG
# The day the weekly email goes out (Monday is 0; Friday is 4).
NEWSLETTER_WEEKDAY = int(os.environ.get("NEWSLETTER_WEEKDAY", "4"))

# "Write to us" on /follow/ (connect app, docs/connect.md): who is emailed when
# someone writes, and the languages they can answer in. The form stays hidden
# until there is someone to reply and mail can be sent.
CONNECT_EMAILS = env_list("CONNECT_EMAILS")
CONNECT_LANGUAGES = env_list("CONNECT_LANGUAGES") or ["en", "es"]
CONNECT_OPEN = bool(CONNECT_EMAILS) and (bool(EMAIL_HOST) or DEBUG)

# Sign-in belongs to Open Word Bible (accounts/authentication.py).
OWB_API_URL = os.environ.get("OWB_API_URL", "https://api.openwordbible.org").rstrip("/")
OWB_API_KEY = os.environ.get("OWB_API_KEY", "")
OWB_TOKEN_CACHE_SECONDS = 300
ADMIN_EMAILS = [e.lower() for e in env_list("ADMIN_EMAILS")]

# The public site, for links back from the API and the admin.
SITE_URL = os.environ.get("SITE_URL", "https://evangelia.life").rstrip("/")

CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

if dsn := os.environ.get("SENTRY_DSN"):
    import sentry_sdk

    sentry_sdk.init(
        dsn=dsn, release=os.environ.get("RENDER_GIT_COMMIT"), send_default_pii=False
    )

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
}

# Ask Evangelia (ask app, docs/ask.md): answers from the site's own pages
# through the Claude API. Hidden on the site until the key is set.
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
ASK_MODEL = os.environ.get("ASK_MODEL", "claude-opus-5-5")
# Questions answered by the API per day (UTC), across all readers.
ASK_DAILY_LIMIT = int(os.environ.get("ASK_DAILY_LIMIT", "300"))
# Dollars of API use per calendar month; past it, the assistant rests until the 1st.
ASK_MONTHLY_BUDGET_USD = float(os.environ.get("ASK_MONTHLY_BUDGET_USD", "50"))
# The same question again within this many days gets the stored answer, free.
ASK_REPEAT_DAYS = int(os.environ.get("ASK_REPEAT_DAYS", "7"))
