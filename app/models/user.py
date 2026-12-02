from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column,relationship

from app.db.database import Base


class User(Base):
    __tablename__ = "users"
    # TODO 1：用户 ID，主键
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )
    # TODO 2：用户名
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )
    # TODO 3：邮箱
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )
    # TODO 4：密码哈希值
    hashed_password: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    documents: Mapped[list["Document"]] = relationship(
    back_populates="user"
    )