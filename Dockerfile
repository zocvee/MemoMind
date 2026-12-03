# 1. 使用 Python 3.14 基础镜像
FROM python:3.14-slim

# 2. 设置容器工作目录
WORKDIR /app

# 3. 先复制依赖文件
COPY requirements.txt requirements.txt

# 4. 安装依赖
RUN pip install --no-cache-dir \
    --timeout=120 \
    --retries=5 \
    --index-url https://mirrors.aliyun.com/pypi/simple/ \
    -r requirements.txt

# 5. 复制项目代码
COPY . .

# 6. 启动 FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]