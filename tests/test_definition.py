"""
Tests for MockForge definition model.
"""

import json
import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from mockforge.definition import (
    MockDefinition,
    Route,
    RouteResponse,
    _generate_example_from_schema,
)


class TestRouteResponse:
    """Tests for RouteResponse."""

    def test_default_response(self):
        resp = RouteResponse()
        assert resp.status == 200
        assert resp.body is None
        assert resp.headers == {}
        assert resp.delay_ms == 0
        assert resp.condition is None

    def test_custom_response(self):
        resp = RouteResponse(
            status=404,
            body={"error": "Not found"},
            headers={"X-Custom": "test"},
            delay_ms=100,
            condition="query.page == '2'",
        )
        assert resp.status == 404
        assert resp.body == {"error": "Not found"}
        assert resp.headers == {"X-Custom": "test"}
        assert resp.delay_ms == 100
        assert resp.condition == "query.page == '2'"


class TestRoute:
    """Tests for Route."""

    def test_route_creation(self):
        route = Route(
            method="GET",
            path="/users",
            responses=[RouteResponse(status=200, body=[])]
        )
        assert route.method == "GET"
        assert route.path == "/users"
        assert len(route.responses) == 1

    def test_method_uppercase(self):
        route = Route(method="get", path="/test")
        assert route.method == "GET"

    def test_default_response(self):
        route = Route(
            method="GET",
            path="/test",
            responses=[
                RouteResponse(status=200, body={"a": 1}),
                RouteResponse(status=400, body={"error": "bad"}, condition="query.x == '1'"),
            ]
        )
        resp = route.get_default_response()
        assert resp.status == 200

    def test_conditional_response(self):
        route = Route(
            method="GET",
            path="/test",
            responses=[
                RouteResponse(status=400, body={"error": "bad"}, condition="query.page == '2'"),
                RouteResponse(status=200, body={"ok": True}),
            ]
        )
        resp = route.get_response_for_request({"page": "2"}, {}, None)
        assert resp.status == 400

        resp = route.get_response_for_request({"page": "1"}, {}, None)
        assert resp.status == 200

    def test_no_responses(self):
        route = Route(method="GET", path="/test")
        resp = route.get_default_response()
        assert resp.status == 200


class TestMockDefinition:
    """Tests for MockDefinition."""

    def _make_definition(self, **kwargs):
        defaults = {
            "routes": [
                Route("GET", "/users", [RouteResponse(200, [])]),
                Route("POST", "/users", [RouteResponse(201, {"id": 1})]),
                Route("GET", "/users/{id}", [RouteResponse(200, {"id": 1, "name": "Alice"})]),
            ],
            "title": "Test API",
            "version": "1.0.0",
        }
        defaults.update(kwargs)
        return MockDefinition(**defaults)

    def test_validate_valid(self):
        defn = self._make_definition()
        errors = defn.validate()
        assert len(errors) == 0

    def test_validate_no_routes(self):
        defn = MockDefinition(routes=[])
        errors = defn.validate()
        assert len(errors) > 0
        assert "No routes" in errors[0]

    def test_validate_invalid_method(self):
        defn = MockDefinition(
            routes=[Route("INVALID", "/test", [RouteResponse()])]
        )
        errors = defn.validate()
        assert len(errors) > 0

    def test_validate_path_must_start_with_slash(self):
        defn = MockDefinition(
            routes=[Route("GET", "test", [RouteResponse()])]
        )
        errors = defn.validate()
        assert any("must start with '/'" in e for e in errors)

    def test_validate_duplicate_route(self):
        defn = MockDefinition(
            routes=[
                Route("GET", "/test", [RouteResponse()]),
                Route("GET", "/test", [RouteResponse()]),
            ]
        )
        errors = defn.validate()
        assert any("Duplicate" in e for e in errors)

    def test_list_routes(self):
        defn = self._make_definition()
        routes = defn.list_routes()
        assert len(routes) == 3
        assert routes[0]["method"] == "GET"
        assert routes[0]["path"] == "/users"

    def test_find_route_exact(self):
        defn = self._make_definition()
        route, params = defn.find_route("GET", "/users")
        assert route is not None
        assert route.path == "/users"
        assert params == {}

    def test_find_route_with_params(self):
        defn = self._make_definition()
        route, params = defn.find_route("GET", "/users/42")
        assert route is not None
        assert params == {"id": "42"}

    def test_find_route_not_found(self):
        defn = self._make_definition()
        route, params = defn.find_route("DELETE", "/users")
        assert route is None

    def test_find_route_with_base_path(self):
        defn = self._make_definition(base_path="/api/v1")
        route, params = defn.find_route("GET", "/api/v1/users")
        assert route is not None

    def test_to_openapi(self):
        defn = self._make_definition()
        spec = defn.to_openapi()
        assert spec["openapi"] == "3.0.0"
        assert "paths" in spec
        assert "/users" in spec["paths"]
        assert "get" in spec["paths"]["/users"]

    def test_to_simple(self):
        defn = self._make_definition()
        simple = defn.to_simple()
        assert "routes" in simple
        assert len(simple["routes"]) == 3

    def test_from_simple(self):
        data = {
            "title": "My API",
            "version": "2.0.0",
            "routes": [
                {
                    "method": "GET",
                    "path": "/items",
                    "status": 200,
                    "body": [{"id": 1, "name": "Item 1"}],
                }
            ]
        }
        defn = MockDefinition.from_simple(data)
        assert defn.title == "My API"
        assert defn.version == "2.0.0"
        assert len(defn.routes) == 1

    def test_from_openapi(self):
        data = {
            "openapi": "3.0.0",
            "info": {"title": "Pet API", "version": "1.0.0"},
            "paths": {
                "/pets": {
                    "get": {
                        "summary": "List pets",
                        "responses": {
                            "200": {
                                "description": "OK",
                                "content": {
                                    "application/json": {
                                        "example": [{"id": 1, "name": "Fido"}]
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        defn = MockDefinition.from_openapi(data)
        assert defn.title == "Pet API"
        assert len(defn.routes) == 1
        assert defn.routes[0].method == "GET"

    def test_roundtrip_simple(self):
        defn = self._make_definition()
        simple = defn.to_simple()
        defn2 = MockDefinition.from_simple(simple)
        assert len(defn2.routes) == len(defn.routes)


class TestGenerateExample:
    """Tests for OpenAPI schema example generation."""

    def test_string_type(self):
        result = _generate_example_from_schema({"type": "string"})
        assert isinstance(result, str)

    def test_integer_type(self):
        result = _generate_example_from_schema({"type": "integer"})
        assert isinstance(result, int)

    def test_object_type(self):
        result = _generate_example_from_schema({
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"},
            }
        })
        assert isinstance(result, dict)
        assert "name" in result
        assert "age" in result

    def test_array_type(self):
        result = _generate_example_from_schema({
            "type": "array",
            "items": {"type": "string"}
        })
        assert isinstance(result, list)

    def test_email_format(self):
        result = _generate_example_from_schema({"type": "string", "format": "email"})
        assert "example.com" in result
