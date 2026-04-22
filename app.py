import itertools
import logging
import os
from typing import Dict

import requests
from flask import Flask, Response, jsonify
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from pythonjsonlogger import jsonlogger


BACKENDS = [
    "https://jsonplaceholder.typicode.com/todos",
    "https://dummyjson.com/todos",
]


def create_logger() -> logging.Logger:
    logger = logging.getLogger("round_robin_service")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = jsonlogger.JsonFormatter(
            "%(asctime)s %(levelname)s %(name)s %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


app = Flask(__name__)
logger = create_logger()
backend_cycle = itertools.cycle(BACKENDS)

request_counter = Counter(
    "backend_requests_total",
    "Total number of requests sent to each backend endpoint",
    ["backend_url"],
)


def fetch_todos_from_backend(backend_url: str) -> Dict:
    timeout = float(os.getenv("HTTP_TIMEOUT_SECONDS", "10"))
    response = requests.get(backend_url, timeout=timeout)
    response.raise_for_status()
    payload = response.json()

    todos_count = 0
    if isinstance(payload, list):
        todos_count = len(payload)
    elif isinstance(payload, dict) and "todos" in payload and isinstance(payload["todos"], list):
        todos_count = len(payload["todos"])

    logger.info(
        "Request forwarded to backend",
        extra={
            "event": "backend_request",
            "backend_url": backend_url,
            "status_code": response.status_code,
            "todos_count": todos_count,
        },
    )

    request_counter.labels(backend_url=backend_url).inc()
    return {"backend_url": backend_url, "data": payload}


@app.route("/todos", methods=["GET"])
def get_todos():
    backend_url = next(backend_cycle)
    try:
        result = fetch_todos_from_backend(backend_url)
        return jsonify(result), 200
    except requests.RequestException as exc:
        logger.error(
            "Backend request failed",
            extra={
                "event": "backend_request_error",
                "backend_url": backend_url,
                "error": str(exc),
            },
        )
        return jsonify({"error": "Failed to fetch todos", "backend_url": backend_url}), 502


@app.route("/metrics", methods=["GET"])
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)
