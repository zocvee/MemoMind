from datetime import datetime
from sqlalchemy import Integer, String, Text, DateTime, func,ForeignKey
from sqlalchemy.orm import Mapped, mapped_column,relationship
from app.db.database import Base
from sqlalchemy import Index

class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(
    Integer,
    primary_key=True
    )

    title: Mapped[str] = mapped_column(
    String,
    nullable=False
    )

    content: Mapped[str] = mapped_column(
    Text,
    nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
    DateTime,
    nullable=False,
    server_default=func.now()
    )

    user_id: Mapped[int] = mapped_column(
    ForeignKey("users.id"),
    nullable=False
    )

    user: Mapped["User"] = relationship(
    back_populates="documents"
    )

    __table_args__ = (
        Index("ix_documents_user_id", "user_id",
        created_at.desc(), id.desc()
        ),
    )