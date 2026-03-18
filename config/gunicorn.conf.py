# config/gunicorn.conf.py
# Gunicorn configuration using Uvicorn workers for ASGI support.
#
# NOTE: As of uvicorn >= 0.30, UvicornWorker was extracted into the
# standalone package: uvicorn-worker
# Install: pip install uvicorn-worker
# Worker class: uvicorn_worker.UvicornWorker

import multiprocessing

# ---------------------------------------------------------------------------
# Server socket
# ---------------------------------------------------------------------------
bind = "127.0.0.1:8000"

# ---------------------------------------------------------------------------
# Worker processes
# ---------------------------------------------------------------------------
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "uvicorn_worker.UvicornWorker"

# ---------------------------------------------------------------------------
# Timeouts
# ---------------------------------------------------------------------------
timeout = 120
keepalive = 5
graceful_timeout = 30

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
accesslog = "-"
errorlog = "-"
loglevel = "info"
