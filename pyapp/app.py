import logging
import os
import random
import time

import requests
from fastapi import FastAPI, HTTPException, Request
from prometheus_client import Counter, Gauge, Histogram, Summary, start_http_server

FLUENTD_URL = os.getenv("FLUENTD_URL", "http://localhost:8080/app.pyapp")
METRICS_PORT = int(os.getenv("METRICS_PORT", "9091"))


class FluentdHandler(logging.Handler):
    def emit(self, record):
        data = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "path": getattr(record, "path", None),
            "order_id": getattr(record, "order_id", None),
        }
        try:
            requests.post(FLUENTD_URL, json=data, timeout=1)
        except requests.RequestException:
            pass


log = logging.getLogger("pyapp")
log.setLevel(logging.DEBUG)
log.addHandler(FluentdHandler())
log.addHandler(logging.StreamHandler())

REQUESTS = Counter("app_requests_total", "HTTP requests", ["method", "path", "status"])
IN_PROGRESS = Gauge("app_in_progress_requests", "Requests in progress")
LATENCY = Histogram("app_request_duration_seconds", "Request latency", ["path"])
ORDER_VALUE = Summary("app_order_value_uah", "Order value")

start_http_server(METRICS_PORT)

app = FastAPI()


def route_path(request):
    route = request.scope.get("route")
    return getattr(route, "path", request.url.path)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    IN_PROGRESS.inc()
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        IN_PROGRESS.dec()
        path = route_path(request)
        LATENCY.labels(path).observe(time.perf_counter() - start)
        REQUESTS.labels(request.method, path, str(status)).inc()


@app.get("/")
def root():
    log.info("root visited", extra={"path": "/"})
    return {"status": "ok"}


@app.get("/orders/{order_id}")
def order(order_id: int):
    time.sleep(random.uniform(0.01, 0.4))
    log.debug("debug details", extra={"path": "/orders", "order_id": order_id})
    if random.random() < 0.2:
        log.error("payment failed", extra={"path": "/orders", "order_id": order_id})
        raise HTTPException(status_code=500, detail="payment failed")
    if random.random() < 0.2:
        log.warning("slow stock check", extra={"path": "/orders", "order_id": order_id})
    ORDER_VALUE.observe(random.uniform(100, 5000))
    log.info("order processed", extra={"path": "/orders", "order_id": order_id})
    return {"order_id": order_id, "status": "processed"}
