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