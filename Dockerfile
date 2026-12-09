FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY birthday/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY birthday/ .

CMD ["sh", "-c", "gunicorn birthday.wsgi:application --bind 0.0.0.0:${PORT:-10000}"]
