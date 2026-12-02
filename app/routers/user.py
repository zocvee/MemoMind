from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.user import UserLogin
from app.services.security import verify_password,create_access_token
from app.db.database import get_db
from app.schemas.user import UserCreate, UserResponse
from app.dependencies import get_current_user
from app.models.user import User
from app.crud.user import (
    get_user_by_username,
    get_user_by_email,
    create_user
)
router = APIRouter(
    prefix="/users",
    tags=["users"]
)
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
    ):
    # 第一步：检查用户名是否重复
    if get_user_by_username(db, user_data.username):
        raise HTTPException(
            status_code=409,
            detail="用户名已存在"
        )
    # 第二步：检查邮箱是否重复
    if get_user_by_email(db, user_data.email):
        raise HTTPException(
            status_code=409,
            detail="邮箱已被注册"
        )
    # 第三步：创建用户
    created_user = create_user(db, user_data)
    # 第四步：返回用户
    return created_user

@router.post("/login")
def login_user(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    # 第一步：根据用户名查询用户
    user = get_user_by_username(db, login_data.username)
    # 第二步：判断用户是否存在
    # 如果不存在，返回 401
    if not user:
        raise HTTPException(
            status_code=401,
            detail="用户名或密码错误"
        )
    # 第三步：验证密码
    # 如果密码错误，返回 401
    if not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="用户名或密码错误"
        )
    # 第四步：暂时返回登录成功
    result_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": result_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
def read_current_user(
    current_user: User = Depends(get_current_user)
    ):
    return current_user
