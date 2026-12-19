import logging
import random
from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.document import DocumentCreate, DocumentResponse, DocumentPageResponse
from app.crud.document import create_document, delete_document, get_documents,get_document,update_document
from fastapi import HTTPException, Query
from app.dependencies import get_current_user
from app.models.user import User
from app.db.redis import redis_client
from app.services.retry import run_with_redis_retry
from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import TimeoutError as RedisTimeoutError

logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/documents",
    tags=["documents"]
)

@router.post("/", response_model=DocumentResponse)
def create_document_api(
    document_data: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    ):
    document = create_document(db, document_data,user_id=current_user.id)
    return document

@router.delete("/{document_id}")
def delete_document_api(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
    ):
    result = delete_document(db, document_id, current_user.id)
    if result is None:
        raise HTTPException(status_code=404, detail="Document not found")
    cache_key = f"document:{current_user.id}:{document_id}"
    try:
        run_with_redis_retry(
            redis_client.delete,
            cache_key
        )
    except (RedisConnectionError, RedisTimeoutError) as exc:
        logger.warning("redis cache delete failed: %s", exc)
    return {"message": "删除成功"}

@router.get("/", response_model=DocumentPageResponse)
def get_documents_api(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: str | None = Query(None)
    ):
    documents, total = get_documents(db,
    user_id=current_user.id,
    page=page,
    page_size=page_size,
    keyword=keyword)
    total_pages = (total + page_size - 1) // page_size
    return {
        "items": documents,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }

@router.get("/{document_id}", response_model=DocumentResponse)
def get_document_api(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
    ):
    cache_key = f"document:{current_user.id}:{document_id}"
    redis_available = True
    try:
        cached_data = run_with_redis_retry(
            redis_client.get,cache_key,
            max_attempts=2,delay=0.1
        )
    except (RedisConnectionError, RedisTimeoutError) as exc:
        logger.warning("redis cache get failed: %s", exc)
        cached_data = None
        redis_available = False
    if cached_data:
        return DocumentResponse.model_validate_json(cached_data)
    document = get_document(
        db,document_id,current_user.id
        )
    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )
    document_data = DocumentResponse.model_validate(document)
    if redis_available:
        try:
            cache_ttl = 120 + random.randint(0, 30)
            redis_client.set(
                cache_key,
                document_data.model_dump_json(),
                ex=cache_ttl
            )
        except (RedisConnectionError, RedisTimeoutError) as exc:
            logger.warning("redis cache set failed: %s", exc)
    return document_data

@router.put("/{document_id}", response_model=DocumentResponse)
def update_document_api(
    document_id: int,
    document_data: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
    ):
    document = update_document(db, document_id, document_data, current_user.id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    cache_key = f"document:{current_user.id}:{document_id}"
    try:
        run_with_redis_retry(
            redis_client.delete,
            cache_key
        )
    except (RedisConnectionError, RedisTimeoutError) as exc:
        logger.warning("redis cache delete failed: %s", exc)
    return document