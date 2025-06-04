#!/bin/sh

echo "⏳ Waiting for Postgres..."

while ! nc -z db 5432; do
  sleep 1
done

echo "🚀 Postgres is up!"

echo "📦 Running migrations..."
python manage.py makemigrations --noinput
python manage.py migrate --noinput

echo "🧹 Collecting static files..."
python manage.py collectstatic --no-input

echo "🔥 Starting Gunicorn..."
exec gunicorn --bind 0.0.0.0:8000 core.wsgi:application