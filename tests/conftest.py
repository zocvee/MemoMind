import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import Base
from app.models.document import Document

@pytest.fixture
def db_session():

    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False
    )

    # TODO 1：根据 Base 创建测试数据库表
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()

    try:
        # TODO 2：把 db 交给测试函数
        yield db
    finally:
        db.close()
        # TODO 3：清理测试数据库表
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()
