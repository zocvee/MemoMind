from app.routers import document
from redis.exceptions import ConnectionError as RedisConnectionError
from unittest.mock import Mock
from app.models.document import Document

def test_get_document_redis_down(client, auth_headers, monkeypatch):
    # ① 创建测试文档
    document_data = {
    "title": "Redis故障测试",
    "content": "验证缓存故障时的数据库回退"
    }
    create_response = client.post("/documents/", headers=auth_headers, json=document_data)
    assert create_response.status_code == 200
    # ② 断言创建成功
    created_document = create_response.json()
    # ③ 获取文档ID
    document_id = created_document["id"]

    def fake_get(key):
        raise RedisConnectionError("Redis connection error")
    mock_get = Mock(side_effect=fake_get)
    mock_set = Mock()
    monkeypatch.setattr(document.redis_client, "get", mock_get)
    monkeypatch.setattr(document.redis_client, "set", mock_set)
    response = client.get(f"/documents/{document_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == document_id
    assert data["title"] == document_data["title"]
    assert data["content"] == document_data["content"]
    assert mock_get.call_count == 2
    assert mock_set.call_count == 0

def test_get_document_redis_set_failed(client, auth_headers, monkeypatch):
    document_data = {
        "title": "Redis缓存设置失败测试",
        "content": "验证缓存设置失败时的数据库回退"
    }
    create_response = client.post("/documents/", headers=auth_headers, json=document_data)
    assert create_response.status_code == 200
    created_document = create_response.json()
    document_id = created_document["id"]

    def fake_set(*args, **kwargs):
        raise RedisConnectionError("Redis set operation failed")
    mock_set = Mock(side_effect=fake_set)
    def fake_get(key):
        return None  # 模拟缓存未命中
    monkeypatch.setattr(document.redis_client, "get", fake_get)
    monkeypatch.setattr(document.redis_client, "set", mock_set)
    response = client.get(f"/documents/{document_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == document_id
    assert data["title"] == document_data["title"]
    assert data["content"] == document_data["content"]
    assert mock_set.call_count == 1

def test_update_document_redis_delete_failed(
    client, auth_headers, monkeypatch, db_session
    ):
    # ① 创建测试文档并获取 ID
    document_data = {
        "title": "Redis删除失败测试",
        "content": "验证缓存删除失败时的数据库回退"
    }
    create_response = client.post("/documents/", headers=auth_headers, json=document_data)
    assert create_response.status_code == 200
    created_document = create_response.json()
    document_id = created_document["id"]

    # ② 使用 Mock 模拟 Redis delete 抛出连接异常
    def fake_delete(key):
        raise RedisConnectionError("Redis delete operation failed")
    mock_delete = Mock(side_effect=fake_delete)
    # ③ 使用 monkeypatch 替换 delete
    monkeypatch.setattr(document.redis_client, "delete", mock_delete)
    # ④ 准备修改后的文档数据
    update_data = {
        "title": "更新后的标题",
        "content": "更新后的内容"
    }
    # ⑤ 携带令牌发送 PUT 请求
    response = client.put(
        f"/documents/{document_id}",headers=auth_headers,json=update_data)
    # ⑥ 断言状态码和修改后的内容
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == document_id
    assert data["title"] == update_data["title"]
    assert data["content"] == update_data["content"]
    # ⑦ 验证 Redis delete 调用次数
    assert mock_delete.call_count == 3
    # ⑧ 回滚尚未提交的事务，排除未提交修改的影响
    db_session.rollback()
    # ⑨ 重新从数据库查询文档
    saved_document = db_session.get(Document, document_id)
    # ⑩ 验证数据库中的数据
    assert saved_document is not None
    assert saved_document.title == update_data["title"]
    assert saved_document.content == update_data["content"]

def test_delete_document_redis_delete_failed(
    client, auth_headers, monkeypatch, db_session
    ):
    # ① 创建测试文档，获取 ID
    document_data = {
        "title": "Redis删除失败测试",
        "content": "验证缓存删除失败时的数据库回退"
    }
    create_response = client.post("/documents/", headers=auth_headers, json=document_data)
    assert create_response.status_code == 200
    created_document = create_response.json()
    document_id = created_document["id"]
    # ② 模拟 Redis delete 连接异常
    def fake_delete(key):
        raise RedisConnectionError("Redis delete operation failed")
    mock_delete = Mock(side_effect=fake_delete)
    # ③ 替换 Redis delete 方法
    monkeypatch.setattr(document.redis_client, "delete", mock_delete)
    # ④ 发送 DELETE 请求
    response = client.delete(f"/documents/{document_id}", headers=auth_headers)
    # ⑤ 验证状态码和返回消息
    assert response.status_code == 200
    assert response.json() == {"message": "删除成功"}
    # ⑥ 验证 Redis delete 调用次数
    assert mock_delete.call_count == 3
    # ⑦ 回滚未提交事务
    db_session.rollback()
    # ⑧ 查询数据库，验证文档确实已删除
    deleted_document = db_session.get(Document, document_id)
    assert deleted_document is None