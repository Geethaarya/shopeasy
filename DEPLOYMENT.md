# ShopEase production deployment

The existing Django application is prepared for a Python-capable host such as Vercel's Python runtime or a conventional WSGI host.

## Required production environment variables

- `DJANGO_SECRET_KEY`: a long random secret, stored only in the host's encrypted environment settings.
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS`: comma-separated hostnames, including the deployed backend hostname.
- `DATABASE_URL`: managed PostgreSQL connection string.
- `DATABASE_SSL_REQUIRE=True` when required by the provider.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: comma-separated HTTPS origins for the frontend and backend.

## Release commands

```bash
python manage.py migrate --noinput
python manage.py collectstatic --noinput
```

The Vercel entrypoint is `api/index.py`. InfinityFree remains unsuitable for executing this Django application; it can only serve the separately generated static frontend.
