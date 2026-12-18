from fastapi import APIRouter,HTTPException,Depends
import logging
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.db.database import get_db
from sqlalchemy.exc import SQLAlchemyError
from app.db.redis import redis_client
from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import TimeoutError as RedisTimeoutError
router = APIRouter()
logger = logging.getLogger(__name__)
@router.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "MemoMind is running"
    }

@router.get("/ready")
def readiness_check(db: Session = Depends(get_db)):
    try:
         db.execute(text("SELECT 1")).scalar_one()
         db_status = "ok"
    except SQLAlchemyError as exc:
        logger.error("Database connection failed: %s", exc)
        raise HTTPException(status_code=503, detail="Database connection failed")

    redis_status = "ok"
    try:
        redis_client.ping()
    except (RedisConnectionError, RedisTimeoutError) as exc:
        logger.warning("Redis connection failed: %s", exc)
        redis_status = "error"
    
    return {
        "database": db_status,
        "redis": redis_status,
        "status": "ready" if redis_status == "ok" and db_status == "ok" 
        else "degraded"
        }
