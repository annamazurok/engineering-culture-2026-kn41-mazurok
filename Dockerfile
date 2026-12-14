FROM python:3.12-slim

WORKDIR /app

# Конфігурація зі змінних оточення, байткод вимкнено, логи без буфера.
# PYTHONPATH: пакет лежить у src/app і в образ не встановлюється.
# APP_HOST=0.0.0.0: інакше сервіс недосяжний ззовні контейнера.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності окремим шаром до коду: кеш Docker не збивається при зміні src/.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Процес не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

EXPOSE 8000
CMD ["python", "-m", "app"]