# MemoMind
[![MemoMind CI](https://github.com/zocvee/MemoMind/actions/workflows/ci.yml/badge.svg)](https://github.com/zocvee/MemoMind/actions/workflows/ci.yml)
## 项目简介

MemoMind 是一个基于 FastAPI 开发的个人文档管理后端系统。

项目使用 PostgreSQL 存储数据，通过 SQLAlchemy ORM 进行数据库操作，
使用 Redis 缓存提高文档读取效率，通过 JWT 实现身份认证，
并通过用户归属校验实现数据隔离。

目前支持用户注册与登录、文档增删改查、关键词搜索及分页查询等功能，
并支持使用 Docker Compose 部署。

## 核心功能

- **用户认证**：支持用户注册、登录及 JWT 身份认证。
- **文档管理**：支持文档的创建、查询、修改与删除。
- **权限控制**：基于当前用户身份校验文档归属，防止跨用户访问与操作。
- **搜索与分页**：支持标题及正文关键词搜索、分页查询与稳定排序，限制单页返回数量。
- **缓存机制**：使用 Redis 缓存文档详情，支持读取重试、异常降级及更新和删除后的缓存清理。
- **健康检查**：提供存活与就绪检查接口，数据库不可用时返回 503，Redis 不可用时支持降级运行。

## 技术栈

| 技术 | 用途 |
|---|---|
| Python | 后端开发语言 |
| FastAPI | 构建 RESTful API |
| PostgreSQL | 关系型数据库，持久化存储用户及文档数据 |
| SQLAlchemy | ORM 映射与数据库操作 |
| Alembic | 数据库结构迁移与版本管理 |
| Redis | 文档详情缓存 |
| Pydantic | 请求数据校验与响应模型定义 |
| Pydantic Settings | 环境变量与应用配置管理 |
| PyJWT | JWT 令牌生成与校验 |
| pwdlib | 用户密码哈希与验证 |
| pytest | 单元测试与接口测试 |
| Docker | 应用容器化 |
| Docker Compose | 多容器服务编排 |
| GitHub Actions | 持续集成与自动化测试 |

## 系统架构

### 整体架构图

```mermaid
flowchart TD
    A[客户端 / Swagger UI] -->|HTTP 请求| B[FastAPI]
    B --> C[用户认证模块]
    B --> D[文档管理模块]
    B --> E[健康检查模块]
    C --> F[SQLAlchemy ORM]
    D --> F
    D --> G[(Redis)]
    F --> H[(PostgreSQL)]
    E --> H
    E --> G
```

### 文档详情缓存流程

```mermaid
flowchart TD
    A[请求文档详情] --> B[验证用户身份]
    B -->|认证通过| C[根据用户 ID 和文档 ID 查询 Redis]
    C --> D{缓存命中？}
    D -->|是| E[返回文档]
    D -->|否| F[按用户归属查询 PostgreSQL]
    C -->|重试后仍不可用| F
    F -->G{文档存在？}
    G -->|否| H[返回404]
    G -->|是| I{Redis可用？}
    I -->|是| J[尝试写入缓存]
    J --> E
    I -->|否| E
```
## 项目结构

```text
MemoMind/
├── .github/
│   └── workflows/
│       └── ci.yml          # GitHub Actions 自动化测试
├── alembic/                # 数据库迁移脚本
├── app/
│   ├── core/               # 应用配置管理
│   ├── crud/               # 数据库增删改查
│   ├── db/                 # 数据库与 Redis 连接管理
│   ├── models/             # SQLAlchemy ORM 模型
│   ├── routers/            # API 路由
│   ├── schemas/            # Pydantic 数据模型
│   ├── services/           # 安全认证与重试服务
│   ├── dependencies.py     # 公共依赖与身份认证
│   ├── exception_handlers.py # 全局异常处理
│   ├── middleware.py       # 请求处理中间件
│   └── main.py             # FastAPI 应用入口
├── tests/                  # 自动化测试
├── .env.example            # 环境变量模板
├── alembic.ini             # Alembic 配置
├── compose.yaml            # 容器编排配置
├── Dockerfile              # 镜像构建配置
├── requirements.txt        # Python 依赖
└── README.md               # 项目说明文档
```

## 快速启动
### 1. 环境要求
- Git
- Docker
- Docker Compose
无需在宿主机额外安装 Python、PostgreSQL 或 Redis。
### 2. 克隆项目
```powershell
git clone https://github.com/zocvee/MemoMind.git
cd MemoMind
```
### 3. 配置环境变量
```powershell
Copy-Item .env.example .env
```
根据实际环境修改 `.env` 中的配置，主要包括：
- `POSTGRES_USER`：数据库用户名
- `POSTGRES_PASSWORD`：数据库密码
- `POSTGRES_DB`：数据库名称
- `SECRET_KEY`：JWT 签名密钥

请勿将包含真实敏感信息的 `.env` 文件提交到 Git 仓库。
### 4. 构建并启动容器
构建并启动:
```powershell
docker compose up -d --build
```
查看状态:
```powershell
docker compose ps
```
### 5. 执行数据库迁移
```powershell
docker compose exec app python -m alembic upgrade head
```
### 6. 访问 API 文档
- [Swagger UI](http://127.0.0.1:8000/docs)
- [就绪检查](http://127.0.0.1:8000/ready)

## API 接口

| 请求方法 | 接口路径 | 功能 | 需要认证 |
|---|---|---|---|
| POST | `/users/register` | 用户注册 | 否 |
| POST | `/users/login` | 用户登录 | 否 |
| GET | `/users/me` | 	获取当前登录用户信息 | 是 |
| POST | `/documents/` | 添加文档 | 是 |
| GET | `/documents/` | 	分页查询当前用户的文档，支持关键词搜索 | 是 |
| GET | `/documents/{document_id}` | 查询用户单篇文档 | 是 |
| PUT | `/documents/{document_id}` | 修改文档 | 是 |
| DELETE | `/documents/{document_id}` | 删除文档 | 是 |
| GET | `/health` | 服务存活检查 | 否 |
| GET | `/ready` | 服务就绪检查 | 否 |

## 自动化测试

项目使用 pytest 进行自动化测试，通过 SQLite 内存数据库和 FakeRedis
实现测试环境与实际开发环境的隔离。

测试覆盖以下内容：

- 用户注册、登录与身份认证
- 密码哈希与 JWT 令牌生成及校验
- 文档创建、字段校验、分页查询与用户数据隔离
- Redis 读写异常、缓存清理失败与降级处理
- 健康检查与测试环境配置校验

本地虚拟环境运行测试：
```powershell
python -m pytest -v
```
在已启动的 Docker 应用容器中运行测试：
```powershell
docker compose exec app python -m pytest -v
```
### 持续集成（CI）

项目使用 GitHub Actions 实现持续集成。

当发生以下事件时，自动执行测试：

- 推送代码（push）
- 创建、重新打开或更新代码的 Pull Request

工作流配置文件位于 `.github/workflows/ci.yml`。

## 技术设计与优化

### 1. 用户数据隔离

- 通过 JWT 验证用户身份，获取当前登录用户 ID。
- 数据库查询、修改与删除操作均校验文档归属，防止跨用户越权访问。
- Redis 使用 `document:{user_id}:{document_id}` 作为缓存键，
  实现不同用户之间的缓存隔离。
- 对不存在或无权访问的文档统一返回 HTTP 404。

### 2. Redis 缓存与故障降级

- 采用 Cache Aside（旁路缓存）模式，优先查询 Redis，
  缓存未命中时查询 PostgreSQL 并尝试回填缓存。
- 文档更新或删除成功后，主动清理对应缓存。
- 针对 Redis 连接异常及超时设置有限次数重试。
- Redis 不可用时降级查询数据库，保障核心业务可用性。
- 设置 120～150 秒的随机缓存过期时间，减少缓存集中失效，
  并限制缓存删除失败时旧数据的存活时间。
- 对缓存操作异常进行日志记录，便于故障排查。

### 3. 数据库查询优化

- 为文档列表查询建立联合索引
  `(user_id, created_at DESC, id DESC)`。
- 利用用户 ID 进行等值过滤，结合索引顺序减少额外排序开销。
- 使用创建时间与主键 ID 进行稳定排序，避免相同时间下的分页顺序不确定。
- 通过 EXPLAIN ANALYZE 分析查询执行计划，验证索引优化效果。

### 4. 数据库连接池与超时控制

- 使用 SQLAlchemy 连接池复用数据库连接，降低连接建立开销。
- 通过 pool_size 和 max_overflow 限制并发连接数量。
- 设置 pool_timeout，避免连接资源耗尽时无限等待。
- 启用 pool_pre_ping，在获取连接时检测连接有效性。
- 设置数据库连接超时，减少数据库不可用时的等待时间。

### 5. 测试环境隔离

- 通过 conftest.py 统一配置测试环境变量及测试夹具（fixture）。
- 使用 SQLite 内存数据库，为数据库测试独立创建与清理表结构。
- 使用 FastAPI dependency_overrides 替换数据库依赖。
- 使用 FakeRedis 和 monkeypatch 模拟 Redis 服务。
- 测试无需依赖外部 PostgreSQL 和 Redis 服务，
  支持在 GitHub Actions 中独立运行。

## 后续计划

- [ ] 接入大语言模型 API
- [ ] 支持 AI 流式对话
- [ ] 实现文档分块与向量化
- [ ] 使用 pgvector 实现向量存储与相似度检索
- [ ] 基于 RAG 实现个人知识库问答