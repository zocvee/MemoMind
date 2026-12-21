from app.schemas.document import DocumentCreate
import pytest
from pydantic import ValidationError
from sqlalchemy import select
from app.crud.document import create_document, get_document, update_document,delete_document
from app.models.document import Document
from app.models.user import User
def test_document_create():
    # 创建一个 DocumentCreate 对象
    document_data = DocumentCreate(title="Test Title", content="Test Content")
    # 使用 assert 检查 title
    assert document_data.title == "Test Title"
    # 使用 assert 检查 content
    assert document_data.content == "Test Content"
def test_document_title_too_long():
    # 创建一个长度为 256 的字符串
    title = "A" * 256
    # 验证创建 DocumentCreate 时会抛出 ValidationError
    with pytest.raises(ValidationError):
        DocumentCreate(title=title, content="Test Content")
def test_db_session(db_session):
    assert db_session is not None
def test_create_document(db_session):
    # 先创建一个测试用户
    test_user = User(
    username="test_user",
    email="test_user@example.com",
    hashed_password="test_hash"
    )
    db_session.add(test_user)
    db_session.commit()
    db_session.refresh(test_user)
    # 1. 准备测试数据
    document_data = DocumentCreate(
        title="pytest测试",
        content="测试数据库保存"
    )
    # 2. 调用 CRUD 创建文档
    created_document = create_document(
        db_session,
        document_data,
        user_id=test_user.id
    )
    # 3. 检查创建后的对象是否有 id
    assert created_document.id is not None
    # 4. 从数据库重新查询这篇文档
    saved_document = db_session.scalars(
        select(Document).where(
            Document.id == created_document.id
        )
    ).first()
    # 5. 检查查询结果
    assert saved_document is not None
    assert saved_document.title == document_data.title
    assert saved_document.content == document_data.content
def test_document_user_isolation(db_session):
    # 1. 创建两个测试用户
    user_a = User(
        username="user_a",
        email="user_a@example.com",
        hashed_password="test_hash"
    )
    user_b = User(
        username="user_b",
        email="user_b@example.com",
        hashed_password="test_hash"
    )
    db_session.add_all([user_a, user_b])
    db_session.commit()
    db_session.refresh(user_a)
    db_session.refresh(user_b)
    # 2. 创建一篇属于用户 A 的文档
    document_data = DocumentCreate(
        title="用户A的文档",
        content="这是用户A的私人内容"
    )
    created_document = create_document(
        db_session,
        document_data,
        user_id=user_a.id
    )
    # 3. 使用用户 B 的 ID 查询这篇文档
    result = get_document(
        db_session,
        created_document.id,
        user_b.id
    )
    # 4. 验证查询结果为 None
    assert result is None
    # ===== 接下来验证 PUT 接口
    update_data = DocumentCreate(
        title="用户B尝试修改",
        content="尝试篡改内容的测试数据"
    )
    update_result = update_document(
        db_session,
        created_document.id,
        update_data,
        user_b.id
    )
    assert update_result is None
    # 验证用户 B 无法删除用户 A 的文档
    delete_result = delete_document(
        db_session,
        created_document.id,
        user_b.id
    )
    assert delete_result is None
    # 确认用户 A 仍然能找到自己的文档
    result_a = get_document(
        db_session,
        created_document.id,
        user_a.id
    )
    assert result_a is not None
def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to MemoMind"
    }
@pytest.mark.parametrize("page,page_size,expected", [
    (1, 10, 200),
    (0, 10, 422),
    (-1, 10, 422),
    (1, 0, 422),
    (1, 101, 422)
    ])
def test_document_pagination(client,auth_headers, page, page_size, expected):
    response = client.get("/documents/", headers=auth_headers,
        params={"page": page, "page_size": page_size})
    assert response.status_code == expected