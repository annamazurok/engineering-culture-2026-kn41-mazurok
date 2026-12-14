# Відкат 0.1.1 на 0.1.0

## Що сталось

Запустила 0.1.1 тією самою командою, що й 0.1.0, змінивши тільки тег:

```bash
docker run --rm -p 8000:8000 ghcr.io/annamazurok/engineering-culture-2026-kn41-mazurok:v0.1.1
```

Перед запуском засікла час (`date +%H:%M:%S`): 21:17:10. Контейнер завершився за кілька секунд. Вивід:

```text
Стартує Starter Service, оточення 
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

Зверніть увагу на порядок: процес стартував, застосунок почав підніматись і лише тоді впав. Тести цього не бачать, бо не піднімають застосунок.

## Як зрозуміли

З рядка

```text
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
```

стало ясно, що образ цілий, а бракує змінної оточення. Це зайняло близько 10 секунд.

## Що зробили

Спершу повернула робочу версію, розбиратись почала потім. Відкат на попередній тег:

```bash
docker run --rm -p 8000:8000 ghcr.io/annamazurok/engineering-culture-2026-kn41-mazurok:v0.1.0
curl http://127.0.0.1:8000/health
date +%H:%M:%S
```

Відповідь `/health`:

```text
{"status":"ok","version":"0.1.0"}
```

Другий `date` показав 21:19:06. Від першого запуску 0.1.1 (21:17:10) до зеленого `/health` на 0.1.0 пройшло 2 хв.

## Що далі

0.1.1 запускається правильно, якщо передати змінну:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/annamazurok/engineering-culture-2026-kn41-mazurok:v0.1.1
```

Це той самий образ, який щойно падав. Змінився не артефакт, а конфігурація: реліз дорівнює артефакт плюс конфігурація. У README зараз стоїть команда з v0.1.0, вона перевірена і працює без додаткових змінних.

## Що зробили б інакше

Інакше написала б release notes 0.1.1: окремим рядком, що тепер обов'язкова `APP_ENV` і як її задати в `docker run`. Інакше й перевіряла б: запускала б образ перед тегом, а не лише тести, бо тести не піднімають сервер і зеленим CI цю помилку не видно.