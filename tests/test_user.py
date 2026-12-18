from app.crud.user import (
    create_user,
    get_user_by_username,
    get_user_by_email
)
from app.schemas.user import UserCreate
from app.services.security import verify_password

def test_create_user(db_session):
    # 1. 准备注册数据
    user_data = UserCreate(
        username="xiaolu",
        email="xiaolu@example.com",
        password="12345678"
    )
    # 2. 创建用户
    created_user = create_user(db_session, user_data)
    # 3. 检查用户 ID
    # TODO
    assert created_user.id is not None
    # 4. 检查密码不是明文
    # TODO
    assert created_user.hashed_password != user_data.password
    # 5. 检查原密码是否验证成功
    # TODO
    assert verify_password(user_data.password, created_user.hashed_password)
    # 6. 根据用户名查询
    # TODO
    found_user = get_user_by_username(db_session, "xiaolu")
    assert found_user is not None
    assert found_user.username == "xiaolu"
    # 7. 根据邮箱查询
    # TODO
    found_email_user = get_user_by_email(db_session, "xiaolu@example.com")
    assert found_email_user is not None
    assert found_email_user.email == "xiaolu@example.com"

def test_register_api(client):
    response = client.post(
        "/users/register",
        json={
            "username": "api_test_user",
            "email": "api_test@example.com",
            "password": "12345678"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["username"] == "api_test_user"
    assert data["email"] == "api_test@example.com"
    assert "hashed_password" not in data

    response = client.post(
        "/users/register",
        json={
            "username": "api_test_user",
            "email": "api_test_2@example.com",
            "password": "12345678"
        }
    )
    assert response.status_code == 409
    assert response.json()["message"] == "用户名已存在"

    response = client.post(
        "/users/register",
        json={
            "username": "api_test_user_2",
            "email": "api_test@example.com",
            "password": "12345678"
        }
    )
    assert response.status_code == 409
    assert response.json()["message"] == "邮箱已被注册"

def test_login_api(client):
    # 1. 注册一个用户
    client.post(
        "/users/register",
        json={
            "username": "login_test_user",
            "email": "login_test@example.com",
            "password": "12345678"
        }
    )
    response = client.post(
        "/users/login",
        json={
            "username": "login_test_user",
            "password": "12345678"
        }
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    me_response = client.get(
    "/users/me",
    headers=headers
    )
    assert me_response.status_code == 200
    assert me_response.json()["username"] == "login_test_user"

def test_login_wrong_password(client):
    # 1. 注册一个用户
    client.post(
        "/users/register",
        json={
            "username": "wrong_password_user",
            "email": "wrong_password@example.com",
            "password": "12345678"
        }
    )
    # 2. 尝试使用错误密码登录
    response = client.post(
        "/users/login",
        json={
            "username": "wrong_password_user",
            "password": "wrong_password"
        }
    )
    assert response.status_code == 401
    assert response.json()["message"] == "用户名或密码错误"

def test_me_without_token(client):
    response = client.get("/users/me")
    assert response.status_code == 401
    assert response.json()["message"] == "未提供认证凭证"