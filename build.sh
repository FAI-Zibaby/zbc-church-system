#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate


# Create the superuser automatically if it doesn't exist
python manage.py createsuperuser --no-input --username admin --email admin@zbc.com || true
python manage.py changepassword admin <<< "FaiZillah123!"