<div align="center">

# 🔥 MockForge

**零依賴的 Python Mock API 伺服器**

用簡單的 YAML/JSON 定義你的 API，秒級啟動一個完整的 Mock 伺服器。

[![CI](https://github.com/gitstq/mockforge/actions/workflows/ci.yml/badge.svg)](https://github.com/gitstq/mockforge/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/mockforge.svg)](https://pypi.org/project/mockforge/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[简体中文](./README.md) | [English](./README_EN.md) | [日本語](./README_JA.md) | [한국어](./README_KO.md) | [Español](./README_ES.md)

</div>

---

## 🎉 專案介紹

MockForge 是一個**零依賴**的 Python CLI 工具，讓你用最簡單的方式定義和啟動 Mock API 伺服器。無論你是前端開發者、測試工程師還是 API 設計師，MockForge 都能幫你：

- 🚀 **秒級啟動**：一個 YAML 檔案，一條指令，立刻擁有可互動的 API
- 🎯 **零依賴**：純 Python 標準庫實現，無需安裝任何第三方套件
- 🔄 **熱重載**：修改定義檔案後自動生效，無需重啟
- 💾 **狀態模擬**：內建 CRUD 狀態引擎，POST/PUT/DELETE 自動管理資料
- 🔀 **條件回應**：根據請求參數回傳不同回應，覆蓋各種測試場景
- 📋 **OpenAPI 相容**：支援匯入 OpenAPI 3.x 規範，也能匯出為 OpenAPI 格式
- 🌐 **CORS 內建**：開箱即用的跨域支援

## ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 📝 簡潔定義 | YAML/JSON 格式定義 API，直觀易讀 |
| ⚡ 零依賴 | 僅使用 Python 標準庫 |
| 🔀 條件回應 | 根據查詢參數、路徑參數選擇不同回應 |
| 🛣️ 路徑參數 | 支援 `/users/{id}` 風格的路徑參數 |
| 💾 狀態模式 | `--stateful` 開啟 CRUD 資料持久化 |
| ⏱️ 延遲模擬 | 全域或單路由模擬網路延遲 |
| 🔄 熱重載 | `--watch` 監聽檔案變更自動刷新 |
| 🌐 CORS 支援 | 預設開啟跨域，可用 `--no-cors` 關閉 |
| 📤 OpenAPI 匯出 | 將定義匯出為 OpenAPI 3.0 規範 |
| 📥 OpenAPI 匯入 | 直接讀取 OpenAPI 3.x 規範作為 Mock 定義 |

## 🚀 快速開始

### 安裝

```bash
pip install mockforge

# 臺灣使用者可使用鏡像源
pip install mockforge -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 30 秒上手

```bash
mockforge init my-api       # 生成範例定義檔案
mockforge serve my-api.yaml # 啟動 Mock 伺服器
curl http://localhost:3000/health  # 測試 API
```

## 📖 詳細使用指南

### 定義檔案格式

```yaml
title: "My API"
version: "1.0.0"
routes:
  - method: GET
    path: /health
    status: 200
    body:
      status: ok
  - method: GET
    path: /users/{id}
    status: 200
    body:
      id: 1
      name: Alice
  - method: GET
    path: /products
    responses:
      - condition: "query.page == '2'"
        status: 200
        body:
          page: 2
      - status: 200
        body:
          page: 1
```

### CLI 指令

```bash
mockforge serve api.yaml --port 8080    # 指定埠號
mockforge serve api.yaml --stateful     # 啟用狀態模式
mockforge serve api.yaml --watch        # 啟用熱重載
mockforge serve api.yaml --latency 200  # 模擬延遲
mockforge init my-api --format json     # JSON 格式範例
mockforge validate api.yaml             # 驗證定義檔案
mockforge export api.yaml --format openapi --output spec.json  # 匯出 OpenAPI
```

## 💡 設計思路與迭代規劃

- **零依賴優先**：所有核心功能僅使用 Python 標準庫
- **設定即程式碼**：一個 YAML 檔案就是完整的 API 定義
- **漸進增強**：從最簡單的靜態 Mock 開始，按需添加進階功能

規劃：WebSocket Mock → 請求錄製回放 → GraphQL Mock → Web UI → 插件系統

## 📦 打包與部署

```dockerfile
FROM python:3.12-slim
RUN pip install mockforge
COPY api.yaml /app/api.yaml
EXPOSE 3000
CMD ["mockforge", "serve", "/app/api.yaml", "--host", "0.0.0.0"]
```

## 🤝 貢獻指南

歡迎貢獻！請閱讀 [CONTRIBUTING.md](./CONTRIBUTING.md)。

1. Fork 本倉庫 → 2. 建立功能分支 → 3. 提交更改 → 4. 推送分支 → 5. 建立 Pull Request

## 📄 開源協議

本專案基於 [MIT License](./LICENSE) 開源。

---

<div align="center">

如果 MockForge 對你有幫助，請給個 ⭐ Star 支持一下！

</div>
