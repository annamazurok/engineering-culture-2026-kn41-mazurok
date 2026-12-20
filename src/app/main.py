"""HTTP-шар сервісу: ендпойнти записів, /health, /metrics і логи JSON."""

import json
import logging
import math
import sys
import time
import uuid
from collections import deque
from collections.abc import Awaitable, Callable
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request, Response

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.storage import storage
from app.summary import router as summary_router


class JsonFormatter(logging.Formatter):
    """Перетворює запис логу на один рядок JSON."""

    def format(self, record: logging.LogRecord) -> str:
        data: dict[str, object] = {
            "ts": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        data.update(getattr(record, "fields", {}))
        return json.dumps(data, ensure_ascii=False)


logger = logging.getLogger("app")
logger.setLevel(logging.INFO)
logger.propagate = False
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)

# Лічильники живуть у пам'яті процесу і після перезапуску починаються з нуля.
counters = {"requests_total": 0, "errors_total": 0}
status_codes: dict[str, int] = {}
durations: deque[float] = deque(maxlen=10_000)


def record_request(status: int, duration_ms: float) -> None:
    counters["requests_total"] += 1
    if status >= 500:
        counters["errors_total"] += 1
    key = str(status)
    status_codes[key] = status_codes.get(key, 0) + 1
    durations.append(duration_ms)


def percentile_95(values: deque[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return round(ordered[index], 2)


def level_for(status: int) -> int:
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO


app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

logger.info(
    "service.start",
    extra={"fields": {"app": settings.app_name, "env": settings.app_env}},
)
app.include_router(summary_router)


@app.middleware("http")
async def observe(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    request_id = uuid.uuid4().hex[:8]
    started = time.perf_counter()
    fields: dict[str, object] = {
        "request_id": request_id,
        "method": request.method,
        "path": request.url.path,
    }
    try:
        response = await call_next(request)
    except Exception as error:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        record_request(500, duration_ms)
        logger.error(
            "request",
            extra={
                "fields": {
                    **fields,
                    "status": 500,
                    "duration_ms": duration_ms,
                    "error": type(error).__name__,
                }
            },
        )
        raise
    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    record_request(response.status_code, duration_ms)
    logger.log(
        level_for(response.status_code),
        "request",
        extra={
            "fields": {
                **fields,
                "status": response.status_code,
                "duration_ms": duration_ms,
            }
        },
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def metrics() -> dict[str, object]:
    """Лічильники запитів. Скидаються після перезапуску."""
    return {
        "requests_total": counters["requests_total"],
        "errors_total": counters["errors_total"],
        "status_codes": dict(status_codes),
        "duration_ms_p95": percentile_95(durations),
    }


@app.get("/items", response_model=list[Item])
def list_items(status: ItemStatus | None = None, sort: str = "created_at") -> list[Item]:
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    logger.info("item.created", extra={"fields": {"item_id": item.id}})
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> None:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    logger.info("item.deleted", extra={"fields": {"item_id": item_id}})
