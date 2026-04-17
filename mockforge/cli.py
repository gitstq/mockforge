"""
MockForge CLI - Command-line interface for MockForge mock API server.
"""

import argparse
import json
import sys
import os
from pathlib import Path

# Fix Windows console encoding for emoji/unicode output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from .server import MockServer
from .loader import load_definition
from .version import __version__


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for MockForge CLI."""
    parser = argparse.ArgumentParser(
        prog="mockforge",
        description="🔥 MockForge - Zero-dependency mock API server. "
                    "Define your API in YAML/JSON, get an instant mock server.",
        epilog="Examples:\n"
               "  mockforge serve api.yaml\n"
               "  mockforge serve api.json --port 8080 --latency 200\n"
               "  mockforge serve openapi.yaml --format openapi\n"
               "  mockforge init my-api            # Generate a sample definition\n"
               "  mockforge validate api.yaml       # Validate definition file\n"
               "  mockforge export api.yaml --format openapi  # Export to OpenAPI spec\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"mockforge {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # serve command
    serve_parser = subparsers.add_parser("serve", help="Start the mock API server")
    serve_parser.add_argument("file", help="Path to API definition file (YAML/JSON/OpenAPI)")
    serve_parser.add_argument(
        "--port", "-p", type=int, default=3000,
        help="Port to listen on (default: 3000)",
    )
    serve_parser.add_argument(
        "--host", default="0.0.0.0",
        help="Host to bind to (default: 0.0.0.0)",
    )
    serve_parser.add_argument(
        "--latency", "-l", type=int, default=0,
        help="Simulated latency in milliseconds (default: 0)",
    )
    serve_parser.add_argument(
        "--format", "-f", choices=["auto", "simple", "openapi"],
        default="auto",
        help="Definition format: auto-detect, simple YAML/JSON, or OpenAPI (default: auto)",
    )
    serve_parser.add_argument(
        "--stateful", action="store_true",
        help="Enable stateful mode: POST/PUT/DELETE modify in-memory data",
    )
    serve_parser.add_argument(
        "--cors", action="store_true", default=True,
        help="Enable CORS headers (default: enabled)",
    )
    serve_parser.add_argument(
        "--no-cors", action="store_true",
        help="Disable CORS headers",
    )
    serve_parser.add_argument(
        "--watch", "-w", action="store_true",
        help="Watch definition file for changes and hot-reload",
    )
    serve_parser.add_argument(
        "--quiet", "-q", action="store_true",
        help="Suppress request logging",
    )

    # init command
    init_parser = subparsers.add_parser("init", help="Generate a sample API definition file")
    init_parser.add_argument("name", help="Name for the sample definition file")
    init_parser.add_argument(
        "--format", "-f", choices=["yaml", "json"],
        default="yaml",
        help="Output format (default: yaml)",
    )

    # validate command
    validate_parser = subparsers.add_parser("validate", help="Validate an API definition file")
    validate_parser.add_argument("file", help="Path to API definition file")

    # export command
    export_parser = subparsers.add_parser("export", help="Export definition to another format")
    export_parser.add_argument("file", help="Path to API definition file")
    export_parser.add_argument(
        "--format", "-f", choices=["openapi", "simple"],
        default="openapi",
        help="Export format (default: openapi)",
    )
    export_parser.add_argument(
        "--output", "-o",
        help="Output file path (default: stdout)",
    )

    return parser


def cmd_init(args: argparse.Namespace) -> int:
    """Generate a sample API definition file."""
    from .templates import generate_sample

    name = args.name
    fmt = args.format

    if fmt == "yaml":
        filename = f"{name}.yaml"
    else:
        filename = f"{name}.json"

    if os.path.exists(filename):
        print(f"❌ File '{filename}' already exists. Remove it or choose another name.")
        return 1

    content = generate_sample(name, fmt)
    Path(filename).write_text(content, encoding="utf-8")
    print(f"✅ Sample definition created: {filename}")
    print(f"   Run: mockforge serve {filename}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    """Validate an API definition file."""
    try:
        definition = load_definition(args.file)
        errors = definition.validate()
        if errors:
            print(f"❌ Validation failed with {len(errors)} error(s):")
            for err in errors:
                print(f"   • {err}")
            return 1
        else:
            print(f"✅ Definition is valid: {args.file}")
            routes = definition.list_routes()
            print(f"   {len(routes)} route(s) defined:")
            for route in routes:
                print(f"   • {route['method']:6s} {route['path']}")
            return 0
    except Exception as e:
        print(f"❌ Failed to load definition: {e}")
        return 1


def cmd_export(args: argparse.Namespace) -> int:
    """Export definition to another format."""
    try:
        definition = load_definition(args.file)
        if args.format == "openapi":
            output = definition.to_openapi()
        else:
            output = definition.to_simple()

        content = json.dumps(output, indent=2, ensure_ascii=False)

        if args.output:
            Path(args.output).write_text(content, encoding="utf-8")
            print(f"✅ Exported to {args.output}")
        else:
            print(content)
        return 0
    except Exception as e:
        print(f"❌ Export failed: {e}")
        return 1


def cmd_serve(args: argparse.Namespace) -> int:
    """Start the mock API server."""
    try:
        definition = load_definition(args.file, fmt=args.format)
    except Exception as e:
        print(f"❌ Failed to load definition: {e}")
        return 1

    errors = definition.validate()
    if errors:
        print(f"❌ Definition validation failed with {len(errors)} error(s):")
        for err in errors:
            print(f"   • {err}")
        return 1

    cors_enabled = not args.no_cors

    server = MockServer(
        definition=definition,
        host=args.host,
        port=args.port,
        latency_ms=args.latency,
        stateful=args.stateful,
        cors=cors_enabled,
        watch=args.watch,
        quiet=args.quiet,
        definition_path=args.file,
    )

    routes = definition.list_routes()
    print()
    print("🔥 MockForge - Mock API Server")
    print(f"   Definition : {args.file}")
    print(f"   Base URL   : http://{args.host}:{args.port}")
    print(f"   Latency    : {args.latency}ms" if args.latency else "   Latency    : none")
    print(f"   Stateful   : {'yes' if args.stateful else 'no'}")
    print(f"   CORS       : {'enabled' if cors_enabled else 'disabled'}")
    print(f"   Hot-reload : {'enabled' if args.watch else 'disabled'}")
    print()
    print(f"   {len(routes)} route(s) available:")
    for route in routes:
        print(f"   • {route['method']:6s} http://{args.host}:{args.port}{route['path']}")
    print()
    print("   Press Ctrl+C to stop")
    print()

    try:
        server.start()
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped.")
    return 0


def main() -> None:
    """Main CLI entry point."""
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    handlers = {
        "serve": cmd_serve,
        "init": cmd_init,
        "validate": cmd_validate,
        "export": cmd_export,
    }

    handler = handlers.get(args.command)
    if handler:
        sys.exit(handler(args))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
