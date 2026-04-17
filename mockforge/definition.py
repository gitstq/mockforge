"""
MockForge Definition Model.

Represents a parsed API definition with routes, responses, and metadata.
"""

import copy
import json
import random
import re
import string
from typing import Any, Dict, List, Optional, Tuple


class RouteResponse:
    """Represents a single mock response for a route."""

    def __init__(
        self,
        status: int = 200,
        body: Any = None,
        headers: Optional[Dict[str, str]] = None,
        delay_ms: int = 0,
        condition: Optional[str] = None,
    ):
        self.status = status
        self.body = body
        self.headers = headers or {}
        self.delay_ms = delay_ms
        self.condition = condition  # e.g. "query.page == '2'"


class Route:
    """Represents a single API route."""

    def __init__(
        self,
        method: str,
        path: str,
        responses: Optional[List[RouteResponse]] = None,
        description: str = "",
        tags: Optional[List[str]] = None,
    ):
        self.method = method.upper()
        self.path = path
        self.responses = responses or []
        self.description = description
        self.tags = tags or []

    def get_default_response(self) -> RouteResponse:
        """Get the default (first non-conditional) response."""
        for resp in self.responses:
            if not resp.condition:
                return resp
        if self.responses:
            return self.responses[0]
        return RouteResponse(status=200, body={"message": "OK"})

    def get_response_for_request(
        self,
        query_params: Dict[str, str],
        path_params: Dict[str, str],
        body: Any,
    ) -> RouteResponse:
        """Select the appropriate response based on request context."""
        for resp in self.responses:
            if resp.condition and self._eval_condition(
                resp.condition, query_params, path_params, body
            ):
                return resp
        return self.get_default_response()

    def _eval_condition(
        self,
        condition: str,
        query: Dict[str, str],
        path_params: Dict[str, str],
        body: Any,
    ) -> bool:
        """Safely evaluate a simple condition string."""
        try:
            # Only allow simple comparisons: query.x == 'y', path.x == 'y'
            # Pattern: (query|path|body).<key> (==|!=|>|<) <value>
            pattern = r"^(query|path|body)\.(\w+)\s*(==|!=|>|<|>=|<=)\s*['\"]?([^'\"]*)['\"]?$"
            m = re.match(pattern, condition.strip())
            if not m:
                return False

            source, key, op, expected = m.groups()

            if source == "query":
                actual = query.get(key, "")
            elif source == "path":
                actual = path_params.get(key, "")
            elif source == "body" and isinstance(body, dict):
                actual = str(body.get(key, ""))
            else:
                return False

            if op == "==":
                return str(actual) == expected
            elif op == "!=":
                return str(actual) != expected
            elif op == ">":
                return float(actual) > float(expected)
            elif op == "<":
                return float(actual) < float(expected)
            elif op == ">=":
                return float(actual) >= float(expected)
            elif op == "<=":
                return float(actual) <= float(expected)
        except Exception:
            pass
        return False


class MockDefinition:
    """
    Represents a complete MockForge API definition.

    Contains all routes, global settings, and metadata.
    """

    def __init__(
        self,
        routes: Optional[List[Route]] = None,
        base_path: str = "",
        title: str = "MockForge API",
        version: str = "1.0.0",
        description: str = "",
        global_headers: Optional[Dict[str, str]] = None,
        global_latency_ms: int = 0,
    ):
        self.routes = routes or []
        self.base_path = base_path.rstrip("/")
        self.title = title
        self.version = version
        self.description = description
        self.global_headers = global_headers or {}
        self.global_latency_ms = global_latency_ms

    def validate(self) -> List[str]:
        """Validate the definition and return a list of error messages."""
        errors = []

        if not self.routes:
            errors.append("No routes defined")
            return errors

        seen_routes = set()
        valid_methods = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}

        for i, route in enumerate(self.routes):
            prefix = f"Route[{i}] {route.method} {route.path}"

            if route.method not in valid_methods:
                errors.append(f"{prefix}: Invalid HTTP method '{route.method}'")

            if not route.path.startswith("/"):
                errors.append(f"{prefix}: Path must start with '/'")

            route_key = f"{route.method}:{route.path}"
            if route_key in seen_routes:
                errors.append(f"{prefix}: Duplicate route definition")
            seen_routes.add(route_key)

            if not route.responses:
                errors.append(f"{prefix}: No responses defined")

        return errors

    def list_routes(self) -> List[Dict[str, str]]:
        """Return a list of route summaries."""
        return [
            {
                "method": r.method,
                "path": self.base_path + r.path,
                "description": r.description,
            }
            for r in self.routes
        ]

    def find_route(self, method: str, path: str) -> Tuple[Optional[Route], Dict[str, str]]:
        """
        Find a matching route for the given method and path.

        Returns (route, path_params) or (None, {}).
        """
        method = method.upper()
        # Strip base_path prefix
        if self.base_path and path.startswith(self.base_path):
            path = path[len(self.base_path):]
        if not path:
            path = "/"

        for route in self.routes:
            if route.method != method:
                continue
            params = self._match_path(route.path, path)
            if params is not None:
                return route, params

        return None, {}

    def _match_path(self, pattern: str, path: str) -> Optional[Dict[str, str]]:
        """
        Match a path against a pattern with {param} placeholders.

        Returns dict of path params if matched, None otherwise.
        """
        # Convert {param} to regex groups
        regex = re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", pattern)
        regex = f"^{regex}$"
        m = re.match(regex, path)
        if m:
            return m.groupdict()
        return None

    def to_openapi(self) -> Dict[str, Any]:
        """Export definition as OpenAPI 3.0 spec."""
        paths: Dict[str, Any] = {}

        for route in self.routes:
            path_key = self.base_path + route.path
            if path_key not in paths:
                paths[path_key] = {}

            method_key = route.method.lower()
            operation: Dict[str, Any] = {
                "summary": route.description or f"{route.method} {route.path}",
                "tags": route.tags,
                "responses": {},
            }

            # Extract path parameters
            params = re.findall(r"\{(\w+)\}", route.path)
            if params:
                operation["parameters"] = [
                    {
                        "name": p,
                        "in": "path",
                        "required": True,
                        "schema": {"type": "string"},
                    }
                    for p in params
                ]

            for resp in route.responses:
                status_str = str(resp.status)
                operation["responses"][status_str] = {
                    "description": f"HTTP {resp.status}",
                    "content": {
                        "application/json": {
                            "example": resp.body,
                        }
                    } if resp.body is not None else {},
                }

            paths[path_key][method_key] = operation

        return {
            "openapi": "3.0.0",
            "info": {
                "title": self.title,
                "version": self.version,
                "description": self.description,
            },
            "paths": paths,
        }

    def to_simple(self) -> Dict[str, Any]:
        """Export definition as MockForge simple format."""
        routes_data = []
        for route in self.routes:
            route_data: Dict[str, Any] = {
                "method": route.method,
                "path": route.path,
            }
            if route.description:
                route_data["description"] = route.description
            if route.tags:
                route_data["tags"] = route.tags

            responses_data = []
            for resp in route.responses:
                resp_data: Dict[str, Any] = {"status": resp.status}
                if resp.body is not None:
                    resp_data["body"] = resp.body
                if resp.headers:
                    resp_data["headers"] = resp.headers
                if resp.delay_ms:
                    resp_data["delay"] = resp.delay_ms
                if resp.condition:
                    resp_data["condition"] = resp.condition
                responses_data.append(resp_data)

            if len(responses_data) == 1:
                route_data.update(responses_data[0])
            else:
                route_data["responses"] = responses_data

            routes_data.append(route_data)

        result: Dict[str, Any] = {"routes": routes_data}
        if self.title != "MockForge API":
            result["title"] = self.title
        if self.version != "1.0.0":
            result["version"] = self.version
        if self.base_path:
            result["base_path"] = self.base_path
        if self.global_headers:
            result["global_headers"] = self.global_headers

        return result

    @classmethod
    def from_simple(cls, data: Dict[str, Any]) -> "MockDefinition":
        """Parse a MockForge simple format definition."""
        routes_data = data.get("routes", data.get("endpoints", []))
        if not isinstance(routes_data, list):
            routes_data = []

        routes = []
        for rd in routes_data:
            if not isinstance(rd, dict):
                continue

            method = rd.get("method", "GET")
            path = rd.get("path", "/")

            # Parse responses
            responses = []
            if "responses" in rd and isinstance(rd["responses"], list):
                for resp_data in rd["responses"]:
                    responses.append(_parse_response(resp_data))
            else:
                # Single response inline
                responses.append(_parse_response(rd))

            routes.append(Route(
                method=method,
                path=path,
                responses=responses,
                description=rd.get("description", ""),
                tags=rd.get("tags", []),
            ))

        return cls(
            routes=routes,
            base_path=data.get("base_path", ""),
            title=data.get("title", "MockForge API"),
            version=data.get("version", "1.0.0"),
            description=data.get("description", ""),
            global_headers=data.get("global_headers", {}),
            global_latency_ms=data.get("latency", 0),
        )

    @classmethod
    def from_openapi(cls, data: Dict[str, Any]) -> "MockDefinition":
        """Parse an OpenAPI 3.x spec into a MockDefinition."""
        info = data.get("info", {})
        paths = data.get("paths", {})
        servers = data.get("servers", [])

        base_path = ""
        if servers:
            from urllib.parse import urlparse
            url = servers[0].get("url", "")
            parsed = urlparse(url)
            base_path = parsed.path.rstrip("/")

        routes = []
        for path, path_item in paths.items():
            if not isinstance(path_item, dict):
                continue

            # Convert OpenAPI {param} to MockForge {param} (same format)
            mock_path = path

            for method, operation in path_item.items():
                if method.upper() not in {
                    "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"
                }:
                    continue
                if not isinstance(operation, dict):
                    continue

                responses = []
                op_responses = operation.get("responses", {})
                for status_str, resp_obj in op_responses.items():
                    try:
                        status = int(status_str)
                    except ValueError:
                        status = 200

                    body = None
                    if isinstance(resp_obj, dict):
                        content = resp_obj.get("content", {})
                        for content_type, content_obj in content.items():
                            if isinstance(content_obj, dict):
                                # Try example, then schema example
                                body = content_obj.get("example")
                                if body is None:
                                    schema = content_obj.get("schema", {})
                                    body = schema.get("example")
                                if body is None:
                                    body = _generate_example_from_schema(
                                        content_obj.get("schema", {})
                                    )
                            break

                    responses.append(RouteResponse(status=status, body=body))

                if not responses:
                    responses.append(RouteResponse(status=200, body={"message": "OK"}))

                routes.append(Route(
                    method=method.upper(),
                    path=mock_path,
                    responses=responses,
                    description=operation.get("summary", ""),
                    tags=operation.get("tags", []),
                ))

        return cls(
            routes=routes,
            base_path=base_path,
            title=info.get("title", "MockForge API"),
            version=info.get("version", "1.0.0"),
            description=info.get("description", ""),
        )


def _parse_response(data: Dict[str, Any]) -> RouteResponse:
    """Parse a response dict into a RouteResponse."""
    status = data.get("status", data.get("statusCode", data.get("code", 200)))
    try:
        status = int(status)
    except (TypeError, ValueError):
        status = 200

    body = data.get("body", data.get("response", data.get("data")))
    headers = data.get("headers", {})
    delay_ms = data.get("delay", data.get("delay_ms", 0))
    condition = data.get("condition", data.get("when"))

    return RouteResponse(
        status=status,
        body=body,
        headers=headers if isinstance(headers, dict) else {},
        delay_ms=int(delay_ms) if delay_ms else 0,
        condition=condition,
    )


def _generate_example_from_schema(schema: Dict[str, Any]) -> Any:
    """Generate a simple example value from a JSON Schema."""
    if not schema:
        return None

    schema_type = schema.get("type", "object")

    if schema_type == "object":
        result = {}
        properties = schema.get("properties", {})
        for prop_name, prop_schema in properties.items():
            result[prop_name] = _generate_example_from_schema(prop_schema)
        return result
    elif schema_type == "array":
        items = schema.get("items", {})
        return [_generate_example_from_schema(items)]
    elif schema_type == "string":
        fmt = schema.get("format", "")
        if fmt == "date-time":
            return "2026-04-17T00:00:00Z"
        elif fmt == "date":
            return "2026-04-17"
        elif fmt == "email":
            return "user@example.com"
        elif fmt == "uri":
            return "https://example.com"
        elif fmt == "uuid":
            return "550e8400-e29b-41d4-a716-446655440000"
        return schema.get("example", "string")
    elif schema_type == "integer":
        return schema.get("example", 0)
    elif schema_type == "number":
        return schema.get("example", 0.0)
    elif schema_type == "boolean":
        return schema.get("example", True)
    elif schema_type == "null":
        return None

    return None
