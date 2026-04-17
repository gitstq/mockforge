"""
Tests for MockForge loader.
"""

import json
import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from mockforge.loader import load_definition, _parse_scalar, _detect_format


class TestParseScalar:
    """Tests for YAML scalar parser."""

    def test_null(self):
        assert _parse_scalar("null") is None
        assert _parse_scalar("~") is None
        assert _parse_scalar("") is None

    def test_boolean(self):
        assert _parse_scalar("true") is True
        assert _parse_scalar("True") is True
        assert _parse_scalar("false") is False

    def test_integer(self):
        assert _parse_scalar("42") == 42
        assert _parse_scalar("0") == 0
        assert _parse_scalar("-1") == -1

    def test_float(self):
        assert _parse_scalar("3.14") == 3.14
        assert _parse_scalar("0.0") == 0.0

    def test_string(self):
        assert _parse_scalar("hello") == "hello"
        assert _parse_scalar('"quoted"') == "quoted"
        assert _parse_scalar("'single'") == "single"


class TestDetectFormat:
    """Tests for format auto-detection."""

    def test_detect_openapi(self):
        data = {"openapi": "3.0.0", "info": {}, "paths": {}}
        assert _detect_format(data) == "openapi"

    def test_detect_swagger(self):
        data = {"swagger": "2.0", "info": {}, "paths": {}}
        assert _detect_format(data) == "openapi"

    def test_detect_simple_routes(self):
        data = {"routes": []}
        assert _detect_format(data) == "simple"

    def test_detect_simple_endpoints(self):
        data = {"endpoints": []}
        assert _detect_format(data) == "simple"

    def test_detect_default(self):
        data = {"something": "else"}
        assert _detect_format(data) == "simple"


class TestLoadDefinition:
    """Tests for loading definition files."""

    def test_load_json(self):
        data = {
            "title": "Test API",
            "version": "1.0.0",
            "routes": [
                {
                    "method": "GET",
                    "path": "/ping",
                    "status": 200,
                    "body": {"pong": True}
                }
            ]
        }
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(data, f)
            f.flush()
            path = f.name

        try:
            defn = load_definition(path)
            assert defn.title == "Test API"
            assert len(defn.routes) == 1
            assert defn.routes[0].path == "/ping"
        finally:
            os.unlink(path)

    def test_load_nonexistent_file(self):
        with pytest.raises(FileNotFoundError):
            load_definition("/nonexistent/file.yaml")

    def test_load_json_with_condition(self):
        data = {
            "routes": [
                {
                    "method": "GET",
                    "path": "/items",
                    "responses": [
                        {"condition": "query.page == '2'", "status": 200, "body": {"page": 2}},
                        {"status": 200, "body": {"page": 1}},
                    ]
                }
            ]
        }
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(data, f)
            f.flush()
            path = f.name

        try:
            defn = load_definition(path)
            assert len(defn.routes) == 1
            assert len(defn.routes[0].responses) == 2
        finally:
            os.unlink(path)

    def test_load_openapi(self):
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
                                        "example": [{"id": 1}]
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(data, f)
            f.flush()
            path = f.name

        try:
            defn = load_definition(path, fmt="openapi")
            assert defn.title == "Pet API"
            assert len(defn.routes) == 1
        finally:
            os.unlink(path)
