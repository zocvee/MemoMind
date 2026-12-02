from pydantic import BaseModel, Field, ConfigDict, EmailStr

class UserCreate(BaseModel):

    # TODO 1：用户名
    # 长度 1~50
    username: str = Field(
        min_length=1,
        max_length=50
    )
    # TODO 2：邮箱
    # 使用 EmailStr
    email: EmailStr
    # TODO 3：密码
    # 最少 8 个字符，最多 128 个字符
    password: str = Field(
        min_length=8,
        max_length=128
    )

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    # TODO 4：用户 ID
    id: int
    # TODO 5：用户名
    username: str
    # TODO 6：邮箱
    email: EmailStr

class UserLogin(BaseModel):
    # TODO 1：用户名
    # 字符串，长度 1~50
    username: str = Field(
        min_length=1,
        max_length=50
    )
    # TODO 2：密码
    # 字符串，长度 8~128
    password: str = Field(
        min_length=8,
        max_length=128
    )