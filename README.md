<div align="center">

# 🔥 MockForge

**零依赖的 Python Mock API 服务器**

用简单的 YAML/JSON 定义你的 API，秒级启动一个完整的 Mock 服务器。

[![CI](https://github.com/gitstq/mockforge/actions/workflows/ci.yml/badge.svg)](https://github.com/gitstq/mockforge/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/mockforge.svg)](https://pypi.org/project/mockforge/)
[![Python](https://img.shields.io/pypi/pyversions/mockforge.svg)](https://pypi.org/project/mockforge/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![零依赖](https://img.shields.io/badge/零依赖-✓-brightgreen.svg)](https://github.com/gitstq/mockforge)

[English](./README_EN.md) | [繁體中文](./README_ZH-TW.md) | [日本語](./README_JA.md) | [한국어](./README_KO.md) | [Español](./README_ES.md)

</div>

---

## 🎉 项目介绍

MockForge 是一个**零依赖**的 Python CLI 工具，让你用最简单的方式定义和启动 Mock API 服务器。无论你是前端开发者、测试工程师还是 API 设计师，MockForge 都能帮你：

- 🚀 **秒级启动**：一个 YAML 文件，一条命令，立刻拥有可交互的 API
- 🎯 **零依赖**：纯 Python 标准库实现，无需安装任何第三方包
- 🔄 **热重载**：修改定义文件后自动生效，无需重启
- 💾 **状态模拟**：内置 CRUD 状态引擎，POST/PUT/DELETE 自动管理数据
- 🔀 **条件响应**：根据请求参数返回不同响应，覆盖各种测试场景
- 📋 **OpenAPI 兼容**：支持导入 OpenAPI 3.x 规范，也能导出为 OpenAPI 格式
- 🌐 **CORS 内置**：开箱即用的跨域支持，前端开发无忧

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 📝 简洁定义 | YAML/JSON 格式定义 API，直观易读 |
| ⚡ 零依赖 | 仅使用 Python 标准库，`pip install` 即可使用 |
| 🔀 条件响应 | 根据查询参数、路径参数选择不同响应 |
| 🛣️ 路径参数 | 支持 `/users/{id}` 风格的路径参数 |
| 💾 状态模式 | `--stateful` 开启 CRUD 数据持久化 |
| ⏱️ 延迟模拟 | 全局或单路由模拟网络延迟 |
| 🔄 热重载 | `--watch` 监听文件变更自动刷新 |
| 🌐 CORS 支持 | 默认开启跨域，可用 `--no-cors` 关闭 |
| 📤 OpenAPI 导出 | 将 MockForge 定义导出为 OpenAPI 3.0 规范 |
| 📥 OpenAPI 导入 | 直接读取 OpenAPI 3.x 规范作为 Mock 定义 |
| ✅ 验证命令 | `mockforge validate` 校验定义文件正确性 |
| 🎬 初始化模板 | `mockforge init` 一键生成示例定义文件 |

## 🚀 快速开始

### 安装

```bash
# 从 PyPI 安装（推荐）
pip install mockforge

# 中国大陆用户可使用镜像源
pip install mockforge -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或从源码安装
git clone https://github.com/gitstq/mockforge.git
cd mockforge
pip install -e .
```

### 30 秒上手

**1. 生成示例定义文件**

```bash
mockforge init my-api
```

**2. 启动 Mock 服务器**

```bash
mockforge serve my-api.yaml
```

**3. 测试 API**

```bash
curl http://localhost:3000/health
curl http://localhost:3000/users
curl http://localhost:3000/users/1
```

就这么简单！

## 📖 详细使用指南

### 定义文件格式

MockForge 使用简洁的 YAML/JSON 格式定义 API：

```yaml
title: "My API"
version: "1.0.0"
description: "My awesome mock API"

# 可选全局设置
base_path: /api/v1    # API 基础路径
latency: 100          # 全局延迟（毫秒）

routes:
  # 简单 GET 端点
  - method: GET
    path: /health
    status: 200
    body:
      status: ok
      version: "1.0.0"

  # 带路径参数的端点
  - method: GET
    path: /users/{id}
    status: 200
    body:
      id: 1
      name: Alice
      email: alice@example.com

  # POST 创建资源
  - method: POST
    path: /users
    status: 201
    body:
      id: 3
      message: "User created successfully"

  # 条件响应：根据查询参数返回不同内容
  - method: GET
    path: /products
    responses:
      - condition: "query.page == '2'"
        status: 200
        body:
          page: 2
          data:
            - id: 3
              name: Product C
      - status: 200
        body:
          page: 1
          data:
            - id: 1
              name: Product A

  # 错误响应
  - method: GET
    path: /error
    status: 500
    body:
      error: "Internal Server Error"
      code: "ERR_INTERNAL"
```

### CLI 命令

```bash
# 启动 Mock 服务器
mockforge serve api.yaml

# 指定端口和主机
mockforge serve api.yaml --port 8080 --host 127.0.0.1

# 启用延迟模拟（200ms）
mockforge serve api.yaml --latency 200

# 启用状态模式（支持 CRUD 操作）
mockforge serve api.yaml --stateful

# 启用热重载
mockforge serve api.yaml --watch

# 静默模式（不输出请求日志）
mockforge serve api.yaml --quiet

# 关闭 CORS
mockforge serve api.yaml --no-cors

# 指定定义格式
mockforge serve openapi-spec.yaml --format openapi

# 生成示例定义文件
mockforge init my-api
mockforge init my-api --format json

# 验证定义文件
mockforge validate api.yaml

# 导出为 OpenAPI 格式
mockforge export api.yaml --format openapi
mockforge export api.yaml --format openapi --output openapi.json
```

### 状态模式（Stateful）

使用 `--stateful` 参数启动后，MockForge 会自动模拟完整的 CRUD 操作：

```bash
mockforge serve api.yaml --stateful
```

此时你可以：

```bash
# 创建资源（自动分配 ID）
curl -X POST http://localhost:3000/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "email": "alice@example.com"}'
# 返回: {"name": "Alice", "email": "alice@example.com", "id": "1"}

# 获取单个资源
curl http://localhost:3000/users/1

# 获取所有资源
curl http://localhost:3000/users

# 更新资源
curl -X PUT http://localhost:3000/users/1 \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Updated"}'

# 删除资源
curl -X DELETE http://localhost:3000/users/1
```

### OpenAPI 兼容

MockForge 支持直接加载 OpenAPI 3.x 规范文件：

```bash
mockforge serve petstore.yaml --format openapi
```

也可以将 MockForge 定义导出为 OpenAPI 格式：

```bash
mockforge export api.yaml --format openapi --output openapi.json
```

### 条件响应

使用 `condition` 字段根据请求参数返回不同响应：

```yaml
routes:
  - method: GET
    path: /search
    responses:
      - condition: "query.type == 'user'"
        status: 200
        body:
          results:
            - name: Alice
      - condition: "query.type == 'product'"
        status: 200
        body:
          results:
            - name: Widget
      - status: 200
        body:
          results: []
```

支持的条件表达式：
- `query.xxx == 'value'` — 匹配查询参数
- `path.xxx == 'value'` — 匹配路径参数
- `body.xxx == 'value'` — 匹配请求体字段
- 支持 `==`, `!=`, `>`, `<`, `>=`, `<=` 运算符

### 全局配置

```yaml
title: "My API"
version: "2.0.0"
description: "API description"
base_path: /api/v1          # API 基础路径前缀
latency: 100                # 全局延迟（毫秒）
global_headers:             # 全局响应头
  X-API-Version: "2.0.0"
  X-Powered-By: "MockForge"
```

## 💡 设计思路与迭代规划

### 设计理念

MockForge 的核心设计理念是**极简主义 + 零依赖**：

1. **零依赖优先**：所有核心功能仅使用 Python 标准库，避免依赖地狱
2. **配置即代码**：一个 YAML 文件就是完整的 API 定义，版本可控、可协作
3. **渐进增强**：从最简单的静态 Mock 开始，按需添加条件响应、状态模式等高级功能
4. **开发者友好**：清晰的 CLI 命令、详细的错误信息、开箱即用的 CORS

### 迭代规划

- [ ] **v1.1** — WebSocket Mock 支持
- [ ] **v1.2** — 请求录制与回放（Proxy 模式）
- [ ] **v1.3** — GraphQL Mock 支持
- [ ] **v1.4** — 内置 Web UI 管理面板
- [ ] **v1.5** — 插件系统（自定义响应生成器）
- [ ] **v2.0** — 分布式 Mock 集群模式

## 📦 打包与部署指南

### 本地开发

```bash
git clone https://github.com/gitstq/mockforge.git
cd mockforge
pip install -e ".[dev]"
python -m pytest tests/ -v
```

### PyPI 发布

```bash
python -m build
python -m twine upload dist/*
```

### Docker 部署

```dockerfile
FROM python:3.12-slim
RUN pip install mockforge
COPY api.yaml /app/api.yaml
EXPOSE 3000
CMD ["mockforge", "serve", "/app/api.yaml", "--host", "0.0.0.0"]
```

```bash
docker build -t mockforge-api .
docker run -p 3000:3000 mockforge-api
```

### 生产部署建议

- 使用 `--host 0.0.0.0` 绑定所有网络接口
- 配置反向代理（Nginx/Caddy）处理 HTTPS
- 使用 `--quiet` 减少日志输出
- 挂载定义文件到容器卷实现动态更新

## 🤝 贡献指南

我们欢迎任何形式的贡献！请阅读 [CONTRIBUTING.md](./CONTRIBUTING.md) 了解详细信息。

### 快速贡献流程

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 开发环境搭建

```bash
pip install -e ".[dev]"
python -m pytest tests/ -v
```

## 📄 开源协议说明

本项目基于 [MIT License](./LICENSE) 开源。你可以自由地使用、修改和分发本软件，包括用于商业目的，只需保留原始版权声明即可。

---

<div align="center">

**如果 MockForge 对你有帮助，请给个 ⭐ Star 支持一下！**

Made with ❤️ by [gitstq](https://github.com/gitstq)

</div>
