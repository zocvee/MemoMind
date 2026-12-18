import logging

from app.middleware import log_request
from fastapi import FastAPI
from app.routers import health
from app.routers.document import router as document_router
from app.routers.user import router as user_router
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.exceptions import RequestValidationError
from app.exception_handlers import (http_exception_handler,validation_exception_handler,general_exception_handler)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
app = FastAPI(title="MemoMind")
app.include_router(user_router)
app.include_router(document_router)
app.include_router(health.router)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)
@app.get("/")
def root():
    return {"message": "Welcome to MemoMind"}

app.middleware("http")(log_request)