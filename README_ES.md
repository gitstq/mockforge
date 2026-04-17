<div align="center">

# 🔥 MockForge

**Servidor Mock API en Python sin dependencias**

Define tu API en YAML/JSON y obtén un servidor mock instantáneo en segundos.

[![CI](https://github.com/gitstq/mockforge/actions/workflows/ci.yml/badge.svg)](https://github.com/gitstq/mockforge/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/mockforge.svg)](https://pypi.org/project/mockforge/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[简体中文](./README.md) | [English](./README_EN.md) | [繁體中文](./README_ZH-TW.md) | [日本語](./README_JA.md) | [한국어](./README_KO.md)

</div>

---

## 🎉 Introducción

MockForge es una herramienta CLI de Python **sin dependencias** que te permite definir y lanzar servidores mock API de la forma más sencilla posible.

- 🚀 **Inicio instantáneo**: Un archivo YAML, un comando y tienes una API interactiva
- 🎯 **Sin dependencias**: Construido completamente con la biblioteca estándar de Python
- 🔄 **Recarga en caliente**: Los cambios en tu archivo de definición se aplican automáticamente
- 💾 **Simulación de estado**: Motor CRUD integrado — POST/PUT/DELETE gestionan datos automáticamente
- 🔀 **Respuestas condicionales**: Retorna diferentes respuestas según los parámetros de la solicitud
- 📋 **Compatible con OpenAPI**: Importa especificaciones OpenAPI 3.x o exporta tus definiciones
- 🌐 **CORS integrado**: Soporte CORS listo para usar

## ✨ Características principales

| Característica | Descripción |
|----------------|-------------|
| 📝 Definición simple | Define APIs en YAML/JSON — intuitivo y legible |
| ⚡ Sin dependencias | Usa solo la biblioteca estándar de Python |
| 🔀 Respuestas condicionales | Selecciona respuestas según parámetros query/path |
| 🛣️ Parámetros de ruta | Soporta parámetros de ruta estilo `/users/{id}` |
| 💾 Modo con estado | `--stateful` habilita persistencia CRUD |
| ⏱️ Simulación de latencia | Retardo de red global o por ruta |
| 🔄 Recarga en caliente | `--watch` actualiza automáticamente ante cambios |
| 🌐 Soporte CORS | Habilitado por defecto, deshabilitar con `--no-cors` |
| 📤 Exportar OpenAPI | Exporta definiciones a especificación OpenAPI 3.0 |
| 📥 Importar OpenAPI | Lee especificaciones OpenAPI 3.x como definiciones mock |

## 🚀 Inicio rápido

### Instalación

```bash
pip install mockforge
```

### Configuración en 30 segundos

```bash
mockforge init my-api       # Generar definición de ejemplo
mockforge serve my-api.yaml # Iniciar servidor mock
curl http://localhost:3000/health  # Probar la API
```

## 📖 Guía detallada

### Formato del archivo de definición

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

### Comandos CLI

```bash
mockforge serve api.yaml --port 8080    # Puerto personalizado
mockforge serve api.yaml --stateful     # Modo con estado
mockforge serve api.yaml --watch        # Recarga en caliente
mockforge serve api.yaml --latency 200  # Simular latencia
mockforge validate api.yaml             # Validar definición
mockforge export api.yaml --format openapi --output spec.json  # Exportar a OpenAPI
```

## 💡 Filosofía de diseño y hoja de ruta

- **Sin dependencias primero**: Todas las funciones principales usan solo la biblioteca estándar de Python
- **Configuración como código**: Un archivo YAML es una definición completa de API
- **Mejora progresiva**: Comienza con mocks estáticos simples, añade funciones avanzadas según sea necesario

Hoja de ruta: Mock WebSocket → Grabación y reproducción de solicitudes → Mock GraphQL → Web UI → Sistema de plugins

## 📦 Empaquetado y despliegue

```dockerfile
FROM python:3.12-slim
RUN pip install mockforge
COPY api.yaml /app/api.yaml
EXPOSE 3000
CMD ["mockforge", "serve", "/app/api.yaml", "--host", "0.0.0.0"]
```

## 🤝 Contribuir

¡Las contribuciones son bienvenidas! Lee [CONTRIBUTING.md](./CONTRIBUTING.md) para más detalles.

1. Haz fork del repositorio → 2. Crea una rama de función → 3. Haz commit de tus cambios → 4. Haz push → 5. Abre un Pull Request

## 📄 Licencia

Este proyecto está licenciado bajo la [Licencia MIT](./LICENSE).

---

<div align="center">

¡Si MockForge te ayuda, dale una ⭐ Star!

</div>
