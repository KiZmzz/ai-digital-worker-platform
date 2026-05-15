# AI 多 Agent 数字员工平台

这是一个企业级 AI 数字员工平台的生产级骨架项目。平台模拟企业内部多个数字员工角色，通过多 Agent 协作完成从需求提交到任务拆解、代码生成、SQL 生成、测试、部署计划、日志分析和知识库检索的自动化流程。

后端使用 Python 3.11、FastAPI、SQLAlchemy、PostgreSQL、pgvector、Redis、Celery、LangGraph、OpenAI API、JWT 和 WebSocket。前端使用 Vue3、TypeScript、Vite、Pinia、Element Plus 和 Axios。

## 当前交付状态

本仓库已经包含完整的前后端代码、数据库迁移、Docker Compose、本地开发说明、测试文件、静态校验脚本和 zip 打包脚本。

需要注意的是，这份交付是“生产级骨架”，也就是架构、模块、接口、数据模型和主流程都已实现，适合作为企业项目起点继续扩展。它不是已经覆盖所有线上安全、审计、计费、权限审批、真实 CI/CD 发布系统的完整商业 SaaS。

当前环境没有 Docker，且前端依赖安装时网络受限，所以本机已完成静态校验和 Python 语法校验，没有执行真实 Docker 容器验收、前端构建和 pytest 全量测试。代码已保留这些验收命令，换到具备 Docker、Python 3.11、Node 和网络的环境即可执行。

## 已实现功能

- 多租户组织模型：用户可属于组织，业务数据通过组织隔离。
- RBAC 权限骨架：内置 `owner`、`admin`、`member`、`viewer` 角色。
- JWT 登录认证：业务接口通过 Bearer Token 访问，并使用 `X-Organization-Id` 指定当前组织。
- 多 Agent 工作流：产品经理、开发、SQL、测试、运维、日志分析、调度 Agent。
- LangGraph 编排：按固定链路推进需求处理流程。
- OpenAI Provider：默认使用 OpenAI Responses API。
- Mock Provider：没有 `OPENAI_API_KEY` 时自动启用，方便离线演示完整流程。
- RAG/Memory：PostgreSQL + pgvector，默认 embedding 维度为 1536。
- Token 统计：记录每次 Agent 调用的模型和 token 用量。
- WebSocket 推送：`/ws/runs/{run_id}` 推送 Agent 状态、消息和产物事件。
- Celery Worker：支持异步执行 Agent 工作流。
- Sandbox Runner：设计为通过 Docker 隔离执行生成的测试/部署计划。
- Docker 不可用兜底：沙箱任务返回 `blocked_requires_docker`，不会在主机直接执行未知代码。
- Vue 管理台：登录、项目、需求提交、运行追踪、任务看板、知识库、日志分析、系统配置。
- Docker Compose：包含 API、Worker、Frontend、PostgreSQL/pgvector 和 Redis。
- Alembic migration：初始化完整数据库表结构。
- 测试骨架：包含认证、多租户隔离、Mock 工作流、知识库检索测试。

## 目录结构

```text
backend/
  app/
    api/                 REST API 与依赖注入
    core/                配置与安全工具
    db/                  SQLAlchemy 模型与会话
    services/            AI Provider、工作流、知识库、沙箱、WebSocket
    workers/             Celery Worker
  alembic/               数据库迁移
  tests/                 后端测试
  Dockerfile
  requirements.txt

frontend/
  src/
    api/                 Axios 与 WebSocket 客户端
    layouts/             管理台布局
    router/              路由
    stores/              Pinia 状态
    views/               页面
    styles/              全局样式
  Dockerfile
  package.json

scripts/
  validate_static.py     静态校验
  package_zip.py         打包 zip

docker-compose.yml
.env.example
README.md
```

## 快速启动：Docker Compose

前置条件：

- Docker Desktop 或兼容 Docker daemon
- 可访问 Docker 镜像仓库

启动命令：

```bash
cp .env.example .env
docker compose up --build
```

服务地址：

- 前端：http://localhost:5173
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs
- PostgreSQL：localhost:5432
- Redis：localhost:6379

Compose 使用 `pgvector/pgvector:pg16` 作为 PostgreSQL 镜像，并挂载 Docker socket 给 API/Worker，用于沙箱执行设计。

## 本地开发启动

### 后端

建议使用 Python 3.11：

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

### Celery Worker

```bash
cd backend
celery -A app.workers.celery_app.celery_app worker --loglevel=info
```

## 演示流程

1. 打开前端页面。
2. 注册第一个用户和组织。
3. 创建项目。
4. 提交需求，并选择立即启动 Agent 工作流。
5. 进入运行追踪页查看 Agent 消息、任务、工具调用和产物。
6. 查看生成的代码、SQL、测试、部署计划、日志分析和 token 用量。

没有配置 `OPENAI_API_KEY` 时，系统会自动使用 Mock Provider，仍然可以跑通完整演示流程。

## 主要 API

统一前缀：`/api/v1`

- `POST /auth/register`：注册用户和组织。
- `POST /auth/login`：登录并获取 JWT。
- `GET /projects` / `POST /projects`：项目列表与创建。
- `GET /requirements` / `POST /requirements`：需求列表与提交。
- `GET /runs`：Agent 运行列表。
- `GET /runs/{run_id}`：运行详情，包括任务、消息、工具调用、产物、部署和 token。
- `POST /runs/{run_id}/retry`：重新执行工作流。
- `GET /knowledge` / `POST /knowledge`：知识库文档列表与入库。
- `GET /knowledge/search?q=...`：知识库检索。
- `GET /logs` / `POST /logs`：日志列表与 AI 分析。
- `GET /usage/summary`：token 汇总。
- `GET /config`：系统配置。

WebSocket：

```text
/ws/runs/{run_id}
```

## 环境变量

常用配置见 `.env.example`：

- `DATABASE_URL`：数据库连接。
- `REDIS_URL`：Redis 连接。
- `SECRET_KEY`：JWT 签名密钥，生产环境必须替换。
- `AI_PROVIDER_MODE`：`auto`、`openai` 或 `mock`。
- `OPENAI_API_KEY`：OpenAI API Key。
- `OPENAI_MODEL`：默认 `gpt-5.5`。
- `OPENAI_EMBEDDING_MODEL`：默认 `text-embedding-3-small`。
- `EMBEDDING_DIMENSIONS`：默认 `1536`。
- `WORKFLOWS_INLINE`：本地演示时可设为 `true`，直接在 API 进程内执行工作流。
- `SANDBOX_REQUIRE_DOCKER`：是否要求 Docker 执行沙箱任务。

## 验证命令

静态校验：

```bash
python3 scripts/validate_static.py
```

后端测试：

```bash
cd backend
pytest
```

前端类型检查和构建：

```bash
cd frontend
npm run typecheck
npm run build
```

重新打包：

```bash
python3 scripts/package_zip.py
```

## 代码完整性说明

这份代码是完整的可扩展项目骨架，不是只有空目录或伪代码。它包含：

- 可启动的 FastAPI 应用入口。
- 完整 SQLAlchemy 数据模型。
- Alembic 初始化迁移。
- JWT 注册/登录。
- 多租户组织上下文。
- Agent 工作流服务。
- OpenAI 与 Mock 双 Provider。
- 知识库入库和检索。
- Docker 沙箱 Runner 接口。
- WebSocket 连接管理。
- Celery Worker。
- Vue3 管理台页面。
- Docker Compose 部署文件。
- 测试与校验脚本。

生产上线前建议继续补充：真实沙箱镜像构建策略、权限审批流、审计日志、OpenAI 成本计费规则、异步事件持久化、CI/CD、前端 e2e 测试、限流、密钥管理和可观测性指标。

