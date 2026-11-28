FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY apps/api/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY apps/api/ .

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate && python manage.py seed_challenges && daphne -b 0.0.0.0 -p ${PORT:-8000} config.asgi:application"]
