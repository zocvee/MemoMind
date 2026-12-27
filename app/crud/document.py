from sqlalchemy.orm import Session

from app.models.document import Document
from app.schemas.document import DocumentCreate
from sqlalchemy import select, or_, func

def create_document(db: Session, 
    document_data: DocumentCreate,user_id: int):
    document = Document(
        title=document_data.title,
        content=document_data.content,
        user_id=user_id
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document

def get_documents(db: Session,
    user_id: int,
    page: int = 1,
    page_size: int = 10,
    keyword: str | None = None):
    offset = (page - 1) * page_size
    query = select(Document).where(
    Document.user_id == user_id
    )
    if keyword:
        query = query.where(or_(
    Document.title.contains(keyword),
    Document.content.contains(keyword)
    ))
    total = db.scalar(
    select(func.count()).select_from(query.subquery())
    )
    documents = db.scalars(
        query
        .order_by(Document.created_at.desc(), Document.id.desc())
        .limit(page_size)
        .offset(offset)
    ).all()
    return documents, total

def delete_document(db: Session, document_id: int, user_id: int):
    document = db.scalar(
        select(Document).where(Document.id == document_id, 
        Document.user_id == user_id)
    )
    if document is None:
        return None
    db.delete(document)
    db.commit()
    return True

def get_document(db: Session, document_id: int, user_id: int):
    document = db.scalar(
        select(Document).where(Document.id == document_id, 
        Document.user_id == user_id)
    )
    if document is None:
        return None
    return document

def update_document(
    db: Session,
    document_id: int,
    document_data: DocumentCreate,
    user_id: int
    ):
    document = db.scalar(
        select(Document).where(Document.id == document_id, 
        Document.user_id == user_id)
    )
    if document is None:
        return None
    document.title = document_data.title
    document.content = document_data.content
    db.commit()
    db.refresh(document)
    return document