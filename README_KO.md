<div align="center">

# 🔥 MockForge

**의존성 제로 Python Mock API 서버**

YAML/JSON으로 API를 정의하고, 몇 초 만에 목 서버를 시작하세요.

[![CI](https://github.com/gitstq/mockforge/actions/workflows/ci.yml/badge.svg)](https://github.com/gitstq/mockforge/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/mockforge.svg)](https://pypi.org/project/mockforge/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[简体中文](./README.md) | [English](./README_EN.md) | [繁體中文](./README_ZH-TW.md) | [日本語](./README_JA.md) | [Español](./README_ES.md)

</div>

---

## 🎉 프로젝트 소개

MockForge는 **의존성이 없는** Python CLI 도구입니다. 가장 간단한 방식으로 목 API 서버를 정의하고 시작할 수 있습니다.

- 🚀 **즉시 시작**: YAML 파일 하나, 명령어 하나로 인터랙티브 API 구축
- 🎯 **의존성 제로**: Python 표준 라이브러리만 사용
- 🔄 **핫 리로드**: 정의 파일 변경 시 자동 반영
- 💾 **상태 모드**: 내장 CRUD 상태 관리 엔진
- 🔀 **조건부 응답**: 요청 매개변수에 따라 다른 응답 반환
- 📋 **OpenAPI 호환**: OpenAPI 3.x 사양 가져오기/내보내기 지원
- 🌐 **CORS 내장**: 크로스 오리진 지원 기본 제공

## ✨ 주요 기능

| 기능 | 설명 |
|------|------|
| 📝 간단한 정의 | YAML/JSON 형식으로 API 정의 |
| ⚡ 의존성 제로 | Python 표준 라이브러리만 사용 |
| 🔀 조건부 응답 | 쿼리/경로 매개변수로 응답 전환 |
| 🛣️ 경로 매개변수 | `/users/{id}` 형식 지원 |
| 💾 상태 모드 | `--stateful`로 CRUD 데이터 지속화 |
| ⏱️ 지연 시뮬레이션 | 전역/라우트별 네트워크 지연 |
| 🔄 핫 리로드 | `--watch`로 파일 변경 자동 감지 |
| 🌐 CORS 지원 | 기본 활성화, `--no-cors`로 비활성화 |
| 📤 OpenAPI 내보내기 | OpenAPI 3.0 사양으로 출력 |
| 📥 OpenAPI 가져오기 | OpenAPI 3.x 사양 직접 읽기 |

## 🚀 빠른 시작

### 설치

```bash
pip install mockforge
```

### 30초 시작하기

```bash
mockforge init my-api       # 샘플 정의 생성
mockforge serve my-api.yaml # 목 서버 시작
curl http://localhost:3000/health  # API 테스트
```

## 📖 자세한 사용법

### 정의 파일 형식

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

### CLI 명령어

```bash
mockforge serve api.yaml --port 8080    # 포트 지정
mockforge serve api.yaml --stateful     # 상태 모드 활성화
mockforge serve api.yaml --watch        # 핫 리로드 활성화
mockforge serve api.yaml --latency 200  # 지연 시뮬레이션
mockforge validate api.yaml             # 정의 파일 검증
mockforge export api.yaml --format openapi --output spec.json  # OpenAPI 내보내기
```

## 💡 설계 철학 및 로드맵

- **의존성 제로 우선**: 모든 핵심 기능은 Python 표준 라이브러리만으로 구현
- **설정 즉 코드**: 하나의 YAML 파일이 완전한 API 정의
- **점진적 개선**: 간단한 정적 목부터 시작하여 필요에 따라 고급 기능 추가

로드맵: WebSocket 목 → 요청 녹화/재생 → GraphQL 목 → Web UI → 플러그인 시스템

## 📦 패키징 및 배포

```dockerfile
FROM python:3.12-slim
RUN pip install mockforge
COPY api.yaml /app/api.yaml
EXPOSE 3000
CMD ["mockforge", "serve", "/app/api.yaml", "--host", "0.0.0.0"]
```

## 🤝 기여하기

기여를 환영합니다! [CONTRIBUTING.md](./CONTRIBUTING.md)를 참조하세요.

1. 저장소 포크 → 2. 기능 브랜치 생성 → 3. 변경 사항 커밋 → 4. 푸시 → 5. Pull Request 생성

## 📄 라이선스

[MIT License](./LICENSE)에 따라 배포됩니다.

---

<div align="center">

MockForge가 도움이 되셨다면 ⭐ Star를 부탁드립니다!

</div>
