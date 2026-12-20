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

## Де логи

Лог друкується в той самий термінал, де запущений сервіс, і з `make run`, і з `docker run`. Зупинити сервіс можна через `Ctrl+C`.

## Як відкотити реліз

Повний порядок у `docs/rollback.md`. Відкат починається з такої команди:

```bash
docker run --rm -p 8000:8000 ghcr.io/annamazurok/engineering-culture-2026-kn41-mazurok:v0.1.0
```