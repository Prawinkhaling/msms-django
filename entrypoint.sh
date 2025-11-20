#!/bin/sh

set -e

# Wait for PostgreSQL to be available
echo "Waiting for PostgreSQL..."
/wait-for-postgres.sh db 5432

# Apply database migrations
echo "Applying database migrations..."
python manage.py migrate --noinput

# Create superuser if environment variables are set and user doesn't exist
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_EMAIL" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
    echo "Creating superuser..."
    python manage.py shell -c "
import os
from django.contrib.auth import get_user_model
User = get_user_model()
username = os.environ.get('DJANGO_SUPERUSER_USERNAME')
email = os.environ.get('DJANGO_SUPERUSER_EMAIL')
password = os.environ.get('DJANGO_SUPERUSER_PASSWORD')
if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username, email, password)
    print('Superuser created successfully.')
else:
    print('Superuser already exists.')
"
else
    echo "Superuser creation skipped - environment variables not set"
fi

# Collect static files (useful for production-like setups)
echo "Collecting static files..."
python manage.py collectstatic --noinput --clear

# Execute the CMD from Dockerfile
exec "$@"