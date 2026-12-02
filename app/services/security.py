from pwdlib import PasswordHash
import os
from dotenv import load_dotenv
import jwt
from datetime import datetime, timedelta, timezone

password_hash = PasswordHash.recommended()

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY 未配置")

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 30

def hash_password(password: str) -> str:
    # TODO：返回密码的哈希值
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    # TODO：验证密码是否匹配
    return password_hash.verify(password, hashed_password)


def create_access_token(data: dict) -> str:
    # 第一步：复制传入的数据
    to_encode = data.copy()
    # 第二步：计算过期时间
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    # 第三步：将过期时间添加到数据中
    to_encode.update({"exp": expire})
    # 第四步：生成 JWT
    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )
    return encoded_jwt


def decode_access_token(token: str) -> dict | None:
    try:
        # 第一步：解码并验证 Token
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        # 第二步：返回 Payload
        return payload

    # 第三步：捕获 JWT 无效或过期的异常
    except jwt.InvalidTokenError:
        return None
