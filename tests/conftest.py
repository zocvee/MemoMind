import os
os.environ["APP_ENV"] = "testing"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-only-secret-key-for-memomind-123456"
os.environ["REDIS_URL"] = "redis://127.0.0.1:6379/15"
import pytest
import fakeredis
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.db.database import Base
from app.models.document import Document
from app.main import app
from app.db.database import get_db
from app.routers import document, health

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
@pytest.fixture
def auth_headers(client):
    # ① 注册测试用户
    register_data = {
        "username": "test_user",
        "email": "test_user@example.com",
        "password": "test_password"
    }
    register_response = client.post("/users/register", json=register_data)
    assert register_response.status_code == 201
    # ② 登录测试用户
    login_data = {
        "username": "test_user",
        "password": "test_password"
    }
    response = client.post("/users/login", json=login_data)
    # ③ 断言登录成功
    assert response.status_code == 200
    # ④ 提取 access_token
    access_token = response.json().get("access_token")
    assert access_token is not None
    # ⑤ 构造 Authorization 请求头
    headers = {"Authorization": f"Bearer {access_token}"}
    # ⑥ 返回请求头
    return headers

@pytest.fixture(autouse=True)
def fake_redis(monkeypatch):
    fake_client = fakeredis.FakeRedis(
        decode_responses=True
    )
    monkeypatch.setattr(
        document, "redis_client", fake_client
    )
    monkeypatch.setattr(
        health, "redis_client", fake_client
    )
    return fake_client