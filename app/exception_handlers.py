from fastapi import Request
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
import logging

async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException
    ):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "code": exc.status_code,
            "message": exc.detail
        }
    )

async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
    ):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "code": 422,
            "message": "Request validation failed",
            "errors": jsonable_encoder(exc.errors())
        }
    )

logger = logging.getLogger(__name__)

async def general_exception_handler(
    request: Request,
    exc: Exception
    ):
    # 第一步：记录异常及完整堆栈
    logger.exception("Unhandled exception occurred: %s", exc)
    # 第二步：返回 JSONResponse
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "code": 500,
            "message": "Internal server error"
        }
    )