from app.db.database import Base, engine
from app.models.document import Document
from app.models.user import User
# 创建数据库表
Base.metadata.create_all(bind=engine)

print("数据库表创建完成")