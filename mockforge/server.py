"""
MockForge HTTP Server.

Zero-dependency HTTP server built on Python's stdlib http.server.
Handles routing, response rendering, CORS, latency simulation, and hot-reload.
"""

import copy
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict, Optional
from urllib.parse import parse_qs, urlparse

from .definition import MockDefinition, Route, RouteResponse


class MockRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for MockForge mock server."""

    # Injected by MockServer
    mock_server: "MockServer" = None  # type: ignore

    def log_message(self, format: str, *args: Any) -> None:
        """Override to use MockForge's logging."""
        if self.mock_server and self.mock_server.quiet:
            return
        timestamp = time.strftime("%H:%M:%S")
        method = self.command
        path = self.path
        status = args[1] if len(args) > 1 else "?"
        print(f"  [{timestamp}] {method:6s} {path}  →  {status}")

    def _send_cors_headers(self) -> None:
        """Send CORS headers."""
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header(
            "Access-Control-Allow-Methods",
            "GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS",
        )
        self.send_header(
            "Access-Control-Allow-Headers",
            "Content-Type, Authorization, X-Requested-With",
        )
        self.send_header("Access-Control-Max-Age", "86400")

    def _read_body(self) -> Any:
        """Read and parse request body."""
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length <= 0:
            return None
        raw = self.rfile.read(content_length)
        content_type = self.headers.get("Content-Type", "")
        if "application/json" in content_type:
            try:
                return json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError:
                return raw.decode("utf-8")
        return raw.decode("utf-8")

    def _get_query_params(self) -> Dict[str, str]:
        """Parse query parameters from URL."""
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        # Flatten single-value lists
        return {k: v[0] if len(v) == 1 else v for k, v in qs.items()}

    def _get_clean_path(self) -> str:
        """Get path without query string."""
        return urlparse(self.path).path

    def _handle_request(self) -> None:
        """Core request handling logic."""
        server = self.mock_server
        definition = server.get_definition()

        clean_path = self._get_clean_path()
        query_params = self._get_query_params()
        body = self._read_body()

        # Handle OPTIONS preflight
        if self.command == "OPTIONS":
            self.send_response(204)
            if server.cors:
                self._send_cors_headers()
            self.end_headers()
            return

        # Find matching route
        route, path_params = definition.find_route(self.command, clean_path)

        if route is None:
            self._send_not_found(clean_path)
            return

        # Get appropriate response
        response = route.get_response_for_request(query_params, path_params, body)

        # Handle stateful operations
        if server.stateful:
            response = server.handle_stateful(
                self.command, clean_path, path_params, body, route, response
            )

        # Apply latency
        total_latency = max(
            server.latency_ms,
            response.delay_ms,
            definition.global_latency_ms,
        )
        if total_latency > 0:
            time.sleep(total_latency / 1000.0)

        # Render response body
        body_bytes = b""
        content_type = "application/json"

        if response.body is None:
            body_bytes = b""
            content_type = "text/plain"
        elif isinstance(response.body, (dict, list)):
            body_bytes = json.dumps(response.body, ensure_ascii=False, indent=2).encode("utf-8")
        elif isinstance(response.body, str):
            # Check if it's a template
            rendered = self._render_template(response.body, path_params, query_params, body)
            # Try to detect if it's JSON string
            stripped = rendered.strip()
            if stripped.startswith("{") or stripped.startswith("["):
                try:
                    parsed = json.loads(stripped)
                    body_bytes = json.dumps(parsed, ensure_ascii=False, indent=2).encode("utf-8")
                except json.JSONDecodeError:
                    body_bytes = rendered.encode("utf-8")
                    content_type = "text/plain"
            else:
                body_bytes = rendered.encode("utf-8")
                content_type = "text/plain"
        else:
            body_bytes = str(response.body).encode("utf-8")
            content_type = "text/plain"

        # Send response
        self.send_response(response.status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body_bytes)))
        self.send_header("X-MockForge", "1.0.0")

        # Global headers
        for k, v in definition.global_headers.items():
            self.send_header(k, v)

        # Route-specific headers
        for k, v in response.headers.items():
            self.send_header(k, v)

        if server.cors:
            self._send_cors_headers()

        self.end_headers()

        if self.command != "HEAD":
            self.wfile.write(body_bytes)

    def _render_template(
        self,
        template: str,
        path_params: Dict[str, str],
        query_params: Dict[str, str],
        body: Any,
    ) -> str:
        """Render simple template variables in response body strings."""
        result = template
        # Replace {{path.param}}
        for k, v in path_params.items():
            result = result.replace(f"{{{{path.{k}}}}}", str(v))
            result = result.replace(f"{{{{{k}}}}}", str(v))
        # Replace {{query.param}}
        for k, v in query_params.items():
            result = result.replace(f"{{{{query.{k}}}}}", str(v))
        # Replace {{body.field}}
        if isinstance(body, dict):
            for k, v in body.items():
                result = result.replace(f"{{{{body.{k}}}}}", str(v))
        return result

    def _send_not_found(self, path: str) -> None:
        """Send a 404 response with helpful info."""
        server = self.mock_server
        definition = server.get_definition()
        available = definition.list_routes()

        body = {
            "error": "Route not found",
            "path": path,
            "method": self.command,
            "available_routes": [
                f"{r['method']} {r['path']}" for r in available
            ],
        }
        body_bytes = json.dumps(body, ensure_ascii=False, indent=2).encode("utf-8")

        self.send_response(404)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body_bytes)))
        self.send_header("X-MockForge", "1.0.0")
        if server.cors:
            self._send_cors_headers()
        self.end_headers()
        self.wfile.write(body_bytes)

    def do_GET(self) -> None:
        self._handle_request()

    def do_POST(self) -> None:
        self._handle_request()

    def do_PUT(self) -> None:
        self._handle_request()

    def do_PATCH(self) -> None:
        self._handle_request()

    def do_DELETE(self) -> None:
        self._handle_request()

    def do_HEAD(self) -> None:
        self._handle_request()

    def do_OPTIONS(self) -> None:
        self._handle_request()


class StatefulStore:
    """
    Simple in-memory store for stateful mock operations.

    Supports basic CRUD simulation:
    - GET /resources → list all
    - GET /resources/{id} → get one
    - POST /resources → create (auto-assign id)
    - PUT/PATCH /resources/{id} → update
    - DELETE /resources/{id} → delete
    """

    def __init__(self) -> None:
        self._store: Dict[str, Dict[str, Any]] = {}
        self._counters: Dict[str, int] = {}
        self._lock = threading.Lock()

    def _resource_key(self, path: str) -> str:
        """Extract resource name from path."""
        parts = [p for p in path.strip("/").split("/") if p]
        if parts:
            return parts[0]
        return "items"

    def get_all(self, resource: str) -> list:
        with self._lock:
            return list(self._store.get(resource, {}).values())

    def get_one(self, resource: str, item_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            return self._store.get(resource, {}).get(item_id)

    def create(self, resource: str, data: Any) -> Dict[str, Any]:
        with self._lock:
            if resource not in self._store:
                self._store[resource] = {}
                self._counters[resource] = 0
            self._counters[resource] += 1
            item_id = str(self._counters[resource])
            item = copy.deepcopy(data) if isinstance(data, dict) else {"data": data}
            item["id"] = item_id
            self._store[resource][item_id] = item
            return item

    def update(self, resource: str, item_id: str, data: Any) -> Optional[Dict[str, Any]]:
        with self._lock:
            if resource not in self._store or item_id not in self._store[resource]:
                return None
            if isinstance(data, dict):
                self._store[resource][item_id].update(data)
            return self._store[resource][item_id]

    def delete(self, resource: str, item_id: str) -> bool:
        with self._lock:
            if resource not in self._store or item_id not in self._store[resource]:
                return False
            del self._store[resource][item_id]
            return True


class MockServer:
    """
    MockForge HTTP server.

    Wraps Python's stdlib HTTPServer with MockForge-specific features:
    - Route matching with path parameters
    - Response selection (conditional, default)
    - Latency simulation
    - CORS support
    - Stateful CRUD simulation
    - Hot-reload (file watching)
    """

    def __init__(
        self,
        definition: MockDefinition,
        host: str = "0.0.0.0",
        port: int = 3000,
        latency_ms: int = 0,
        stateful: bool = False,
        cors: bool = True,
        watch: bool = False,
        quiet: bool = False,
        definition_path: Optional[str] = None,
    ):
        self._definition = definition
        self._definition_lock = threading.Lock()
        self.host = host
        self.port = port
        self.latency_ms = latency_ms
        self.stateful = stateful
        self.cors = cors
        self.watch = watch
        self.quiet = quiet
        self.definition_path = definition_path
        self._stateful_store = StatefulStore()

    def get_definition(self) -> MockDefinition:
        with self._definition_lock:
            return self._definition

    def set_definition(self, definition: MockDefinition) -> None:
        with self._definition_lock:
            self._definition = definition

    def handle_stateful(
        self,
        method: str,
        path: str,
        path_params: Dict[str, str],
        body: Any,
        route: Route,
        default_response: RouteResponse,
    ) -> RouteResponse:
        """Handle stateful CRUD operations."""
        parts = [p for p in path.strip("/").split("/") if p]
        if not parts:
            return default_response

        resource = parts[0]
        item_id = parts[1] if len(parts) > 1 else None

        if method == "GET":
            if item_id:
                item = self._stateful_store.get_one(resource, item_id)
                if item is None:
                    return RouteResponse(
                        status=404,
                        body={"error": "Not found", "id": item_id},
                    )
                return RouteResponse(status=200, body=item)
            else:
                items = self._stateful_store.get_all(resource)
                return RouteResponse(status=200, body=items)

        elif method == "POST":
            item = self._stateful_store.create(resource, body or {})
            return RouteResponse(status=201, body=item)

        elif method in ("PUT", "PATCH"):
            if item_id:
                updated = self._stateful_store.update(resource, item_id, body or {})
                if updated is None:
                    return RouteResponse(
                        status=404,
                        body={"error": "Not found", "id": item_id},
                    )
                return RouteResponse(status=200, body=updated)

        elif method == "DELETE":
            if item_id:
                deleted = self._stateful_store.delete(resource, item_id)
                if not deleted:
                    return RouteResponse(
                        status=404,
                        body={"error": "Not found", "id": item_id},
                    )
                return RouteResponse(status=204, body=None)

        return default_response

    def _watch_file(self) -> None:
        """Watch definition file for changes and hot-reload."""
        if not self.definition_path or not os.path.exists(self.definition_path):
            return

        from .loader import load_definition

        last_mtime = os.path.getmtime(self.definition_path)

        while True:
            time.sleep(1)
            try:
                mtime = os.path.getmtime(self.definition_path)
                if mtime != last_mtime:
                    last_mtime = mtime
                    try:
                        new_def = load_definition(self.definition_path)
                        errors = new_def.validate()
                        if errors:
                            print(f"\n  ⚠️  Hot-reload failed (validation errors):")
                            for err in errors:
                                print(f"     • {err}")
                        else:
                            self.set_definition(new_def)
                            routes = new_def.list_routes()
                            print(f"\n  🔄 Hot-reloaded: {len(routes)} route(s)")
                    except Exception as e:
                        print(f"\n  ⚠️  Hot-reload failed: {e}")
            except Exception:
                break

    def start(self) -> None:
        """Start the mock server (blocking)."""
        # Inject server reference into handler class
        handler_class = type(
            "BoundMockRequestHandler",
            (MockRequestHandler,),
            {"mock_server": self},
        )

        httpd = HTTPServer((self.host, self.port), handler_class)

        if self.watch and self.definition_path:
            watcher = threading.Thread(target=self._watch_file, daemon=True)
            watcher.start()

        httpd.serve_forever()
