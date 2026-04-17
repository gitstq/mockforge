<div align="center">

# 🔥 MockForge

**Zero-dependency Python Mock API Server**

Define your API in YAML/JSON, get an instant mock server in seconds.

[![CI](https://github.com/gitstq/mockforge/actions/workflows/ci.yml/badge.svg)](https://github.com/gitstq/mockforge/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/mockforge.svg)](https://pypi.org/project/mockforge/)
[![Python](https://img.shields.io/pypi/pyversions/mockforge.svg)](https://pypi.org/project/mockforge/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Zero Dependencies](https://img.shields.io/badge/zero_dependencies-✓-brightgreen.svg)](https://github.com/gitstq/mockforge)

[简体中文](./README.md) | [繁體中文](./README_ZH-TW.md) | [日本語](./README_JA.md) | [한국어](./README_KO.md) | [Español](./README_ES.md)

</div>

---

## 🎉 Introduction

MockForge is a **zero-dependency** Python CLI tool that lets you define and launch mock API servers in the simplest way possible. Whether you're a frontend developer, QA engineer, or API designer, MockForge helps you:

- 🚀 **Instant startup**: One YAML file, one command, and you have an interactive API
- 🎯 **Zero dependencies**: Built entirely on Python's standard library — no third-party packages needed
- 🔄 **Hot reload**: Changes to your definition file take effect automatically
- 💾 **State simulation**: Built-in CRUD state engine — POST/PUT/DELETE automatically manage data
- 🔀 **Conditional responses**: Return different responses based on request parameters
- 📋 **OpenAPI compatible**: Import OpenAPI 3.x specs or export your definitions to OpenAPI format
- 🌐 **CORS built-in**: Cross-origin support out of the box

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 📝 Simple definition | Define APIs in YAML/JSON — intuitive and readable |
| ⚡ Zero dependencies | Uses only Python standard library |
| 🔀 Conditional responses | Select different responses based on query/path params |
| 🛣️ Path parameters | Supports `/users/{id}` style path parameters |
| 💾 Stateful mode | `--stateful` enables CRUD data persistence |
| ⏱️ Latency simulation | Global or per-route network delay |
| 🔄 Hot reload | `--watch` auto-refreshes on file changes |
| 🌐 CORS support | Enabled by default, disable with `--no-cors` |
| 📤 OpenAPI export | Export definitions to OpenAPI 3.0 spec |
| 📥 OpenAPI import | Read OpenAPI 3.x specs as mock definitions |
| ✅ Validation | `mockforge validate` checks definition correctness |
| 🎬 Init template | `mockforge init` generates sample definitions |

## 🚀 Quick Start

### Installation

```bash
# Install from PyPI (recommended)
pip install mockforge

# Install from source
git clone https://github.com/gitstq/mockforge.git
cd mockforge
pip install -e .
```

### 30-Second Setup

**1. Generate a sample definition**

```bash
mockforge init my-api
```

**2. Start the mock server**

```bash
mockforge serve my-api.yaml
```

**3. Test your API**

```bash
curl http://localhost:3000/health
curl http://localhost:3000/users
curl http://localhost:3000/users/1
```

That's it!

## 📖 Detailed Usage Guide

### Definition File Format

MockForge uses a simple YAML/JSON format:

```yaml
title: "My API"
version: "1.0.0"
description: "My awesome mock API"

# Optional global settings
base_path: /api/v1
latency: 100  # milliseconds

routes:
  # Simple GET endpoint
  - method: GET
    path: /health
    status: 200
    body:
      status: ok
      version: "1.0.0"

  # Endpoint with path parameters
  - method: GET
    path: /users/{id}
    status: 200
    body:
      id: 1
      name: Alice
      email: alice@example.com

  # POST to create resources
  - method: POST
    path: /users
    status: 201
    body:
      id: 3
      message: "User created successfully"

  # Conditional responses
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

  # Error response
  - method: GET
    path: /error
    status: 500
    body:
      error: "Internal Server Error"
      code: "ERR_INTERNAL"
```

### CLI Commands

```bash
# Start mock server
mockforge serve api.yaml

# Custom port and host
mockforge serve api.yaml --port 8080 --host 127.0.0.1

# Simulate latency (200ms)
mockforge serve api.yaml --latency 200

# Enable stateful mode (CRUD operations)
mockforge serve api.yaml --stateful

# Enable hot reload
mockforge serve api.yaml --watch

# Quiet mode (no request logging)
mockforge serve api.yaml --quiet

# Disable CORS
mockforge serve api.yaml --no-cors

# Specify definition format
mockforge serve openapi-spec.yaml --format openapi

# Generate sample definition
mockforge init my-api
mockforge init my-api --format json

# Validate definition
mockforge validate api.yaml

# Export to OpenAPI format
mockforge export api.yaml --format openapi
mockforge export api.yaml --format openapi --output openapi.json
```

### Stateful Mode

Enable CRUD simulation with `--stateful`:

```bash
mockforge serve api.yaml --stateful
```

Then you can:

```bash
# Create (auto-assigned ID)
curl -X POST http://localhost:3000/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "email": "alice@example.com"}'

# Read one
curl http://localhost:3000/users/1

# Read all
curl http://localhost:3000/users

# Update
curl -X PUT http://localhost:3000/users/1 \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Updated"}'

# Delete
curl -X DELETE http://localhost:3000/users/1
```

### OpenAPI Compatibility

Load OpenAPI 3.x specs directly:

```bash
mockforge serve petstore.yaml --format openapi
```

Export to OpenAPI:

```bash
mockforge export api.yaml --format openapi --output openapi.json
```

### Conditional Responses

Use the `condition` field to return different responses based on request parameters:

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

Supported conditions:
- `query.xxx == 'value'` — Match query parameters
- `path.xxx == 'value'` — Match path parameters
- `body.xxx == 'value'` — Match request body fields
- Operators: `==`, `!=`, `>`, `<`, `>=`, `<=`

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero dependencies first**: All core features use only Python's standard library
2. **Configuration as code**: One YAML file is a complete API definition — version-controlled and collaborative
3. **Progressive enhancement**: Start with simple static mocks, add conditional responses and stateful mode as needed
4. **Developer-friendly**: Clear CLI commands, detailed error messages, CORS out of the box

### Roadmap

- [ ] **v1.1** — WebSocket mock support
- [ ] **v1.2** — Request recording & replay (proxy mode)
- [ ] **v1.3** — GraphQL mock support
- [ ] **v1.4** — Built-in Web UI dashboard
- [ ] **v1.5** — Plugin system (custom response generators)
- [ ] **v2.0** — Distributed mock cluster mode

## 📦 Packaging & Deployment

### Local Development

```bash
git clone https://github.com/gitstq/mockforge.git
cd mockforge
pip install -e ".[dev]"
python -m pytest tests/ -v
```

### PyPI Release

```bash
python -m build
python -m twine upload dist/*
```

### Docker Deployment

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

### Production Tips

- Use `--host 0.0.0.0` to bind all network interfaces
- Configure a reverse proxy (Nginx/Caddy) for HTTPS
- Use `--quiet` to reduce log output
- Mount definition files as volumes for dynamic updates

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](./CONTRIBUTING.md) for details.

### Quick Contribution Guide

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup

```bash
pip install -e ".[dev]"
python -m pytest tests/ -v
```

## 📄 License

This project is licensed under the [MIT License](./LICENSE). You are free to use, modify, and distribute this software, including for commercial purposes, provided you retain the original copyright notice.

---

<div align="center">

**If MockForge helps you, please give it a ⭐ Star!**

Made with ❤️ by [gitstq](https://github.com/gitstq)

</div>
