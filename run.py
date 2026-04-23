"""
Start the MCP HTTP server for ChatGPT Apps.

Usage
-----
  python run.py                  # hot reload ON, port 2091
  python run.py --port 3000      # custom port
  python run.py --no-reload      # disable hot reload (production)
"""

import argparse
import subprocess
import sys


def main() -> None:
    parser = argparse.ArgumentParser(
        description="MCP server for ChatGPT Apps (equipment rental / retail catalog demo)"
    )
    parser.add_argument("--port", type=int, default=2091, help="HTTP port (default: 2091)")
    parser.add_argument("--no-reload", action="store_true", help="Disable hot reload")
    args = parser.parse_args()

    print(f"MCP server  →  http://0.0.0.0:{args.port}/mcp")
    print(f"Expose via ngrok:  ngrok http {args.port}")
    print(f"Hot reload: {'OFF' if args.no_reload else 'ON — edit mcp_template/ and the server restarts automatically'}\n")

    cmd = [
        sys.executable, "-m", "uvicorn",
        "asgi:app",
        "--port", str(args.port),
        "--host", "0.0.0.0",
    ]
    if not args.no_reload:
        cmd += ["--reload", "--reload-dir", "mcp_template"]

    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
