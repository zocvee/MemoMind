from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.crud.user import get_user_by_id
from app.services.security import decode_access_token

security = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db)
    ):
    # 第一步：检查是否携带 Token
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="未提供认证凭证"
        )
    # 第二步：提取 Token
    token = credentials.credentials
    # 第三步：解码 Token
    payload = decode_access_token(token)
    # 如果解码失败，返回 401
    if payload is None:
       raise HTTPException(
           status_code=401,
            detail="Token 无效或已过期"
        )
    # 第四步：获取用户 ID
    user_id = int(payload.get("sub"))
    # 第五步：根据 ID 查询用户
    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="用户不存在"
        )
    # 第六步：返回用户
    return user