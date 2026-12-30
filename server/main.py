from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Literal

from mcp.server.fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse
import uvicorn

APP_NAME = "Big Pie Last30Days"
ENGINE_HOME = Path(os.getenv("LAST30DAYS_HOME", "/opt/last30days-skill")).resolve()
PYTHON = os.getenv("LAST30DAYS_PYTHON", "/usr/local/bin/python")
ENGINE_SCRIPT = ENGINE_HOME / "skills" / "last30days" / "scripts" / "last30days.py"
TIMEOUT_SECONDS = int(os.getenv("ENGINE_TIMEOUT_SECONDS", "240"))

mcp = FastMCP(APP_NAME, stateless_http=True, json_response=True)


@mcp.custom_route("/health", methods=["GET"])
async def health(_: Request) -> JSONResponse:
    return JSONResponse({"ok": True, "service": APP_NAME})


def _run_engine(args: list[str], *, stdin_text: str | None = None) -> dict:
    if not ENGINE_SCRIPT.is_file():
        raise RuntimeError(
            f"Last30Days engine not found at {ENGINE_SCRIPT}. Check the Docker build and LAST30DAYS_HOME."
        )

    env = os.environ.copy()
    env.pop("LAST30DAYS_NATIVE_SEARCH", None)
    current_excludes = [x.strip() for x in env.get("EXCLUDE_SOURCES", "").split(",") if x.strip()]
    if "polymarket" not in current_excludes:
        current_excludes.append("polymarket")
    env["EXCLUDE_SOURCES"] = ",".join(current_excludes)

    command = [PYTHON, str(ENGINE_SCRIPT), *args]
    try:
        completed = subprocess.run(
            command,
            input=stdin_text,
            text=True,
            capture_output=True,
            timeout=TIMEOUT_SECONDS,
            cwd=str(ENGINE_HOME),
            env=env,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"Research timed out after {TIMEOUT_SECONDS} seconds.") from exc

    stdout = completed.stdout.strip()
    stderr = completed.stderr.strip()
    if completed.returncode != 0:
        raise RuntimeError(
            f"Last30Days exited with code {completed.returncode}. "
            f"stdout: {stdout[-3000:]} stderr: {stderr[-3000:]}"
        )

    try:
        payload = json.loads(stdout)
    except json.JSONDecodeError:
        payload = {"report": stdout}
    return {"result": payload, "diagnostics": stderr[-4000:] if stderr else None}


@mcp.tool()
def research_topic(
    topic: str,
    depth: Literal["quick", "standard", "deep"] = "standard",
) -> dict:
    """Research a Roblox, game-development, creator-economy, or marketing topic using Last30Days."""
    topic = topic.strip()
    if not topic or len(topic) > 500:
        raise ValueError("topic must contain 1-500 characters")

    args = ["--emit=json", "--json-profile=raw", "--auto-resolve"]
    if depth == "quick":
        args.append("--quick")
    elif depth == "deep":
        args.append("--deep")
    args.append(topic)
    return _run_engine(args)


@mcp.tool()
def diagnose_sources() -> dict:
    """Check which Last30Days research sources are available and their health."""
    return _run_engine(["--diagnose", "--emit=json"])


@mcp.tool()
def plugin_status() -> dict:
    """Return adapter configuration status without exposing secrets."""
    return {
        "service": APP_NAME,
        "engine_script_found": ENGINE_SCRIPT.is_file(),
        "engine_home": str(ENGINE_HOME),
        "python_configured": bool(PYTHON),
        "timeout_seconds": TIMEOUT_SECONDS,
        "credentials_present": {
            key: bool(os.getenv(key))
            for key in ["SCRAPECREATORS_API_KEY", "X_BEARER_TOKEN", "OPENAI_API_KEY", "OPENROUTER_API_KEY"]
        },
    }


class BearerTokenMiddleware:
    """Small ASGI guard for the remote MCP endpoint. /health stays public."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope.get("path") != "/health":
            expected = os.getenv("MCP_AUTH_TOKEN", "")
            headers = dict(scope.get("headers", []))
            supplied = headers.get(b"authorization", b"").decode("latin-1")
            if not expected:
                response = JSONResponse({"error": "MCP_AUTH_TOKEN is not configured"}, status_code=503)
                await response(scope, receive, send)
                return
            if supplied != f"Bearer {expected}":
                response = JSONResponse({"error": "Unauthorized"}, status_code=401)
                await response(scope, receive, send)
                return
        await self.app(scope, receive, send)


if __name__ == "__main__":
    app = BearerTokenMiddleware(mcp.streamable_http_app())
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
