import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import Base
from app.models.document import Document
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import get_db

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

@pytest.fixture
def client(db_session):

    # TODO 1：定义一个替代 get_db 的函数
    def override_get_db():
        yield db_session

    # TODO 2：告诉 FastAPI 使用替代依赖
    app.dependency_overrides[get_db] = override_get_db

    try:
        # TODO 3：创建 TestClient，并 yield 给测试函数
        yield TestClient(app)
    finally:
        # TODO 4：清除依赖覆盖
        app.dependency_overrides.pop(get_db, None)
