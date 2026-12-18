import logging
from time import perf_counter
from fastapi import Request

logger = logging.getLogger(__name__)


async def log_request(request: Request, call_next):
    start_time = perf_counter()
    response = await call_next(request)
    end_time = perf_counter()
    request_time = (end_time - start_time) * 1000
    logger.info(f"{request.method} {request.url.path} {response.status_code} {request_time:.2f} ms")
    response.headers["X-Process-Time-Ms"] = f"{request_time:.2f}"
    return response