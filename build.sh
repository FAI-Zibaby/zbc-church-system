#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate


# Create the superuser automatically if it doesn't exist
if [[ -n "${DJANGO_SUPERUSER_USERNAME}" ]]; then
    python manage.py createsuperuser --noinput || true
fi