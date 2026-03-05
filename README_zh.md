# Cloud API — 留学生汇率查询

基于欧洲央行 (ECB) 数据的汇率查询 API，通过 [Frankfurter](https://www.frankfurter.app/) 获取实时汇率。

**Cloud 部署学习路线图 — 第 2 个项目**（从 GitHub Pages 静态站 → **Render.com PaaS 后端服务**）

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查 |
| GET | `/api/rate?from=EUR&to=CNY` | 今日汇率 |
| GET | `/api/convert?from=EUR&to=CNY&amount=800` | 货币换算 |
| GET | `/api/history?from=EUR&to=CNY&days=30` | 历史汇率趋势 |
| GET | `/api/currencies` | 支持的货币列表 |

## 快速开始

```bash
# 安装依赖
uv sync --group dev

# 本地运行
uv run uvicorn app.main:app --reload

# 运行测试
uv run pytest -v

# Docker 运行
docker build -t cloud-api .
docker run -p 8000:8000 cloud-api
```

访问 `http://localhost:8000/docs` 查看交互式 API 文档。

## 技术栈

- **FastAPI** — 异步 Web 框架，自动生成 OpenAPI 文档
- **httpx** — 异步 HTTP 客户端
- **pydantic-settings** — 类型安全的环境变量管理
- **Docker** — 容器化部署（python:3.11-slim + uv）
- **GitHub Actions** — CI 流水线（测试 → Docker 构建 → 推送到 GHCR）
- **Render.com** — PaaS 自动部署

## 学到了什么

1. **Docker 容器化** — Dockerfile 分层构建，把应用打包成可移植的容器
2. **PaaS 部署** — Render.com 连接 GitHub 自动构建部署，冷启动机制
3. **环境变量管理** — pydantic-settings 类型安全读取，`.env` 本地 / Render 面板云端
4. **API Proxy 模式** — 包装第三方 API，统一响应格式，隔离上游变化
5. **CI Pipeline** — GitHub Actions 自动测试 + Docker 构建 + GHCR 推送

## 费用

$0/月 — 所有服务均在免费额度内。
