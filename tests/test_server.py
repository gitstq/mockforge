"""
Tests for MockForge server.
"""

import json
import sys
import os
import threading
import time
import urllib.request
import urllib.error
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from mockforge.definition import MockDefinition, Route, RouteResponse
from mockforge.server import MockServer, StatefulStore


class TestStatefulStore:
    """Tests for the stateful data store."""

    def test_create_and_get(self):
        store = StatefulStore()
        item = store.create("users", {"name": "Alice"})
        assert item["name"] == "Alice"
        assert "id" in item

        retrieved = store.get_one("users", item["id"])
        assert retrieved == item

    def test_get_all(self):
        store = StatefulStore()
        store.create("users", {"name": "Alice"})
        store.create("users", {"name": "Bob"})
        all_items = store.get_all("users")
        assert len(all_items) == 2

    def test_update(self):
        store = StatefulStore()
        item = store.create("users", {"name": "Alice"})
        updated = store.update("users", item["id"], {"name": "Alice Updated"})
        assert updated["name"] == "Alice Updated"

    def test_delete(self):
        store = StatefulStore()
        item = store.create("users", {"name": "Alice"})
        assert store.delete("users", item["id"]) is True
        assert store.get_one("users", item["id"]) is None

    def test_delete_nonexistent(self):
        store = StatefulStore()
        assert store.delete("users", "999") is False

    def test_get_nonexistent(self):
        store = StatefulStore()
        assert store.get_one("users", "1") is None

    def test_empty_get_all(self):
        store = StatefulStore()
        assert store.get_all("users") == []

    def test_auto_increment_id(self):
        store = StatefulStore()
        item1 = store.create("users", {"name": "Alice"})
        item2 = store.create("users", {"name": "Bob"})
        assert int(item2["id"]) > int(item1["id"])


class TestMockServerIntegration:
    """Integration tests for MockServer with real HTTP requests."""

    @pytest.fixture
    def server_and_port(self):
        """Start a mock server on a free port and return (server, port)."""
        definition = MockDefinition(
            routes=[
                Route("GET", "/health", [RouteResponse(200, {"status": "ok"})]),
                Route("GET", "/users", [RouteResponse(200, {"total": 0, "data": []})]),
                Route("GET", "/users/{id}", [
                    RouteResponse(200, {"id": 1, "name": "Alice"})
                ]),
                Route("POST", "/users", [
                    RouteResponse(201, {"id": 3, "message": "created"})
                ]),
                Route("DELETE", "/users/{id}", [
                    RouteResponse(204, None)
                ]),
            ],
            title="Test API",
        )

        # Find a free port
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()

        server = MockServer(
            definition=definition,
            host="127.0.0.1",
            port=port,
            latency_ms=0,
            stateful=False,
            cors=True,
            quiet=True,
        )

        thread = threading.Thread(target=server.start, daemon=True)
        thread.start()
        time.sleep(0.3)  # Wait for server to start

        yield server, port

    def _get(self, port: int, path: str) -> tuple:
        """Make a GET request and return (status, body)."""
        url = f"http://127.0.0.1:{port}{path}"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                return resp.status, body
        except urllib.error.HTTPError as e:
            body = json.loads(e.read().decode("utf-8"))
            return e.code, body

    def test_get_health(self, server_and_port):
        server, port = server_and_port
        status, body = self._get(port, "/health")
        assert status == 200
        assert body["status"] == "ok"

    def test_get_users(self, server_and_port):
        server, port = server_and_port
        status, body = self._get(port, "/users")
        assert status == 200
        assert "data" in body

    def test_get_user_by_id(self, server_and_port):
        server, port = server_and_port
        status, body = self._get(port, "/users/1")
        assert status == 200
        assert body["id"] == 1

    def test_404_not_found(self, server_and_port):
        server, port = server_and_port
        status, body = self._get(port, "/nonexistent")
        assert status == 404
        assert "error" in body

    def test_post(self, server_and_port):
        server, port = server_and_port
        url = f"http://127.0.0.1:{port}/users"
        data = json.dumps({"name": "New"}).encode("utf-8")
        req = urllib.request.Request(
            url, data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            assert resp.status == 201
            assert "id" in body

    def test_cors_headers(self, server_and_port):
        server, port = server_and_port
        url = f"http://127.0.0.1:{port}/health"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as resp:
            assert resp.headers.get("Access-Control-Allow-Origin") == "*"

    def test_mockforge_header(self, server_and_port):
        server, port = server_and_port
        url = f"http://127.0.0.1:{port}/health"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as resp:
            assert resp.headers.get("X-MockForge") == "1.0.0"


class TestMockServerStateful:
    """Integration tests for stateful mode."""

    @pytest.fixture
    def stateful_server(self):
        """Start a stateful mock server."""
        definition = MockDefinition(
            routes=[
                Route("GET", "/items", [RouteResponse(200, [])]),
                Route("GET", "/items/{id}", [RouteResponse(200, {})]),
                Route("POST", "/items", [RouteResponse(201, {})]),
                Route("PUT", "/items/{id}", [RouteResponse(200, {})]),
                Route("DELETE", "/items/{id}", [RouteResponse(204, None)]),
            ],
            title="Stateful Test API",
        )

        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()

        server = MockServer(
            definition=definition,
            host="127.0.0.1",
            port=port,
            latency_ms=0,
            stateful=True,
            cors=True,
            quiet=True,
        )

        thread = threading.Thread(target=server.start, daemon=True)
        thread.start()
        time.sleep(0.3)

        yield server, port

    def test_stateful_crud_cycle(self, stateful_server):
        server, port = stateful_server
        base = f"http://127.0.0.1:{port}"

        # Create
        data = json.dumps({"name": "Test Item"}).encode("utf-8")
        req = urllib.request.Request(
            f"{base}/items", data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            assert resp.status == 201
            assert body["name"] == "Test Item"
            item_id = body["id"]

        # Read
        req = urllib.request.Request(f"{base}/items/{item_id}")
        with urllib.request.urlopen(req) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            assert resp.status == 200
            assert body["name"] == "Test Item"

        # List
        req = urllib.request.Request(f"{base}/items")
        with urllib.request.urlopen(req) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            assert resp.status == 200
            assert len(body) >= 1

        # Update
        data = json.dumps({"name": "Updated Item"}).encode("utf-8")
        req = urllib.request.Request(
            f"{base}/items/{item_id}", data=data,
            headers={"Content-Type": "application/json"},
            method="PUT",
        )
        with urllib.request.urlopen(req) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            assert resp.status == 200
            assert body["name"] == "Updated Item"

        # Delete
        req = urllib.request.Request(f"{base}/items/{item_id}", method="DELETE")
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 204
