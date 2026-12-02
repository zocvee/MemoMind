from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate
from app.services.security import hash_password

def get_user_by_username(
    db: Session,
    username: str
    ) -> User | None:
    user = db.scalar(
        select(User).where(
            # TODO：根据 username 查询
            User.username == username
        )
    )
    return user

def get_user_by_email(
    db: Session,
    email: str
    ) -> User | None:
    # TODO：根据 email 查询用户
    email_user = db.scalar(
        select(User).where(
            User.email == email
        )
    )
    return email_user

def create_user(
    db: Session,
    user_data: UserCreate
    ) -> User:
    # 第一步：创建 User ORM 对象
    user = User(
        username=user_data.username,
        email=user_data.email,
        # TODO：密码需要先进行哈希处理
        hashed_password=hash_password(user_data.password)
    )
    # 第二步：将对象加入 Session
    db.add(user)
    # 第三步：提交事务
    db.commit()
    # 第四步：刷新对象
    db.refresh(user)
    # 第五步：返回 user
    return user


def get_user_by_id(
    db: Session,
    user_id: int
    ) -> User | None:

    # 第一步：根据 ID 查询 User
    user = db.scalar(
        select(User).where(
            # TODO：填写查询条件
            User.id == user_id
        )
    )
    # 第二步：返回查询结果
    return user
