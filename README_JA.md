<div align="center">

# 🔥 MockForge

**ゼロ依存の Python Mock API サーバー**

YAML/JSON で API を定義し、数秒でモックサーバーを起動。

[![CI](https://github.com/gitstq/mockforge/actions/workflows/ci.yml/badge.svg)](https://github.com/gitstq/mockforge/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/mockforge.svg)](https://pypi.org/project/mockforge/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[简体中文](./README.md) | [English](./README_EN.md) | [繁體中文](./README_ZH-TW.md) | [한국어](./README_KO.md) | [Español](./README_ES.md)

</div>

---

## 🎉 プロジェクト紹介

MockForge は**ゼロ依存**の Python CLI ツールです。シンプルな方法でモック API サーバーを定義・起動できます。

- 🚀 **即座に起動**：YAML ファイル1つ、コマンド1つでインタラクティブな API を構築
- 🎯 **ゼロ依存**：Python 標準ライブラリのみで動作
- 🔄 **ホットリロード**：定義ファイルの変更が自動反映
- 💾 **ステートフルモード**：CRUD 状態管理エンジン内蔵
- 🔀 **条件付きレスポンス**：リクエストパラメータに基づく応答切り替え
- 📋 **OpenAPI 互換**：OpenAPI 3.x 仕様のインポート・エクスポート対応
- 🌐 **CORS 内蔵**：クロスオリジン対応をデフォルトで提供

## ✨ 主な機能

| 機能 | 説明 |
|------|------|
| 📝 シンプル定義 | YAML/JSON 形式で API を定義 |
| ⚡ ゼロ依存 | Python 標準ライブラリのみ使用 |
| 🔀 条件付きレスポンス | クエリ/パスパラメータで応答を切り替え |
| 🛣️ パスパラメータ | `/users/{id}` 形式に対応 |
| 💾 ステートフルモード | `--stateful` で CRUD データ永続化 |
| ⏱️ レイテンシシミュレート | グローバル/ルート単位の遅延設定 |
| 🔄 ホットリロード | `--watch` でファイル変更を自動検知 |
| 🌐 CORS サポート | デフォルト有効、`--no-cors` で無効化 |
| 📤 OpenAPI エクスポート | OpenAPI 3.0 仕様として出力 |
| 📥 OpenAPI インポート | OpenAPI 3.x 仕様を直接読み込み |

## 🚀 クイックスタート

### インストール

```bash
pip install mockforge
```

### 30秒で始める

```bash
mockforge init my-api       # サンプル定義を生成
mockforge serve my-api.yaml # モックサーバーを起動
curl http://localhost:3000/health  # API をテスト
```

## 📖 詳しい使い方

### 定義ファイル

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

### CLI コマンド

```bash
mockforge serve api.yaml --port 8080    # ポート指定
mockforge serve api.yaml --stateful     # ステートフルモード
mockforge serve api.yaml --watch        # ホットリロード
mockforge serve api.yaml --latency 200  # レイテンシ設定
mockforge validate api.yaml             # 定義ファイルの検証
mockforge export api.yaml --format openapi --output spec.json  # OpenAPI エクスポート
```

## 💡 設計思想とロードマップ

- **ゼロ依存優先**：Python 標準ライブラリのみで全コア機能を実装
- **設定即コード**：1つの YAML ファイルが完全な API 定義
- **段階的拡張**：シンプルなモックから始め、必要に応じて高度な機能を追加

ロードマップ：WebSocket モック → リクエスト録画・再生 → GraphQL モック → Web UI → プラグインシステム

## 📦 パッケージングとデプロイ

```dockerfile
FROM python:3.12-slim
RUN pip install mockforge
COPY api.yaml /app/api.yaml
EXPOSE 3000
CMD ["mockforge", "serve", "/app/api.yaml", "--host", "0.0.0.0"]
```

## 🤝 コントリビュート

コントリビュートを歓迎します！[CONTRIBUTING.md](./CONTRIBUTING.md) をご覧ください。

1. リポジトリをフォーク → 2. フィーチャーブランチを作成 → 3. 変更をコミット → 4. プッシュ → 5. Pull Request を作成

## 📄 ライセンス

[MIT License](./LICENSE) の下で公開されています。

---

<div align="center">

MockForge がお役に立ちましたら、⭐ Star をお願いします！

</div>
