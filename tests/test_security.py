from app.services.security import hash_password, verify_password
import jwt
from datetime import datetime, timezone
from app.core.config import settings
from app.services.security import (
    create_access_token,
    decode_access_token,
    ALGORITHM
)

def test_password_hash():
    password = "12345678"
    # 1. 生成密码哈希
    hashed_password = hash_password(password)
    # TODO 2. 检查哈希值与原密码不同
    assert hashed_password != password
    # TODO 3. 检查正确密码能否验证成功
    assert verify_password(password, hashed_password) == True
    # TODO 4. 检查错误密码能否验证失败
    assert verify_password("wrongpassword", hashed_password) == False
def test_create_access_token():
    # 1. 准备用户数据
    data = {"sub": "1"}
    # 2. 创建 Token
    token = create_access_token(data)
    # 3. 解码 Token
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[ALGORITHM]
    )
    # TODO 4：检查用户 ID
    assert payload.get("sub") == "1"
    # TODO 5：检查过期时间
    assert payload["exp"] > datetime.now(timezone.utc).timestamp()

def test_decode_access_token():
    # 1. 准备数据
    data = {"sub": "1"}
    # 2. 创建 Token
    token = create_access_token(data)
    # 3. 解码 Token
    payload = decode_access_token(token)
    # 4. 检查用户 ID
    # TODO
    assert payload is not None
    assert payload.get("sub") == "1"
    # 5. 测试无效 Token
    # TODO
    assert decode_access_token("invalid-token") is None