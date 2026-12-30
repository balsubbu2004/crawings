#!/usr/bin/env bash
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
# Creates the admin login on first deploy; skips if it already exists.
python manage.py createsuperuser --no-input || true