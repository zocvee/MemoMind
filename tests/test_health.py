from app.routers import health
from redis.exceptions import ConnectionError as RedisConnectionError
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

def test_ready_redis_down(client, monkeypatch):

    # ① 定义模拟函数，主动抛出Redis连接异常
    def fake_ping():
        raise RedisConnectionError("Redis connection error")
    # ② 使用monkeypatch替换ping方法
    monkeypatch.setattr(health.redis_client, "ping", fake_ping)
    # ③ 使用client请求 /ready
    response = client.get("/ready")
    # ④ 断言HTTP状态码
    assert response.status_code == 200
    # ⑤ 断言数据库状态
    data = response.json()
    assert data["database"] == "ok"
    # ⑥ 断言Redis状态
    assert data["redis"] == "error"
    # ⑦ 断言整体服务状态
    assert data["status"] == "degraded"

def test_ready_database_down(client, monkeypatch):
    def fake_execute(self, *args, **kwargs):
        raise SQLAlchemyError("Database connection error")
    monkeypatch.setattr(Session, "execute", fake_execute)
    response = client.get("/ready")
    assert response.status_code == 503
    data = response.json()
    assert data["success"] is False
    assert data["code"] == 503
    assert data["message"] == "Database connection failed"