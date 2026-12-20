# Runbook

## Як запустити

З вихідного коду:

```bash
make run
```

З образу релізу:

```bash
docker run --rm -p 8000:8000 ghcr.io/annamazurok/engineering-culture-2026-kn41-mazurok:v0.1.1
```

## Як перевірити, що сервіс живий

```bash
curl -i http://127.0.0.1:8000/health
```

Очікувана відповідь: `200` і тіло `{"status":"ok","version":"0.1.1"}`.

Скрипт, який повертає код виходу (`0` живий, `1` ні):

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
echo $?
```

Лічильники запитів, помилок і p95 тривалості:

```bash
curl http://127.0.0.1:8000/metrics
```

## Де логи

Кожен запит це один рядок JSON у stdout з полями `ts`, `level`, `event`, `request_id`, `method`, `path`, `status`, `duration_ms`. Щоб мати логи у файлі, запускай так:

```bash
make run > service.log 2>&1
```

Фільтр за кодом відповіді:

```bash
grep '"status": 500' service.log
```

Перші рядки файла пише uvicorn, вони не є JSON. Якщо сервіс запущено з образу, логи йдуть у stdout контейнера: `docker logs <ім'я контейнера>`. Зупинити сервіс можна через `Ctrl+C`.

## Як відкотити реліз

Повний порядок у `docs/rollback.md`. Відкат починається з такої команди:

```bash
docker run --rm -p 8000:8000 ghcr.io/annamazurok/engineering-culture-2026-kn41-mazurok:v0.1.0
```