#!/usr/bin/env python3
"""Discover a running local editor MCP server and optionally identify its Godot project."""

import argparse
import asyncio
from contextlib import asynccontextmanager
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
from urllib.parse import urlsplit


class ProbeError(ValueError):
    """A connection answered with evidence that failed the selected check."""


def loopback_url(value):
    parsed = urlsplit(value)
    if (parsed.scheme not in {"http", "https"} or parsed.hostname not in {"127.0.0.1", "::1"}
            or not parsed.port or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment or not parsed.path or "\\" in value):
        raise ProbeError("Supply an explicit loopback MCP endpoint with a port and path")
    return value


@asynccontextmanager
async def editor_session(url, seconds, token=None):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    url = loopback_url(url)
    major = int(version("mcp").split(".", 1)[0])
    if major == 2:
        from httpx2 import AsyncClient
        read_timeout = seconds
    elif major == 1:
        from datetime import timedelta
        from httpx import AsyncClient
        read_timeout = timedelta(seconds=seconds)
    else:
        raise ProbeError("Use a supported installed MCP Python SDK")
    headers = {"Authorization": "Bearer " + token} if token else {}
    async with AsyncClient(headers=headers, timeout=seconds, trust_env=False, follow_redirects=False) as http:
        async with streamable_http_client(url, http_client=http) as streams:
            async with ClientSession(*streams[:2], read_timeout_seconds=read_timeout) as session:
                yield session


async def discover_tools(session):
    from mcp.types import PaginatedRequestParams

    info = (await session.initialize()).model_dump(mode="json", by_alias=True)
    tools, cursor = {}, None
    for _ in range(20):
        page = await session.list_tools(params=PaginatedRequestParams(cursor=cursor)) if cursor else await session.list_tools()
        for tool in page.tools:
            if tool.name in tools:
                raise ProbeError("The server advertised duplicate tool names")
            tools[tool.name] = tool.model_dump(mode="json", by_alias=True)
        cursor = page.model_dump(mode="json", by_alias=True).get("nextCursor")
        if not cursor:
            return info, tools
    raise ProbeError("Tool discovery exceeded the page limit")


async def call_object(session, tools, name, arguments):
    from jsonschema import validate

    if name not in tools:
        raise ProbeError("Missing advertised tool " + name)
    validate(arguments, tools[name]["inputSchema"])
    result = (await session.call_tool(name, arguments=arguments)).model_dump(mode="json", by_alias=True)
    if result.get("isError"):
        raise ProbeError(name + " reported a tool error")
    content = result.get("structuredContent")
    if not isinstance(content, dict):
        parts = [part["text"] for part in result.get("content", []) if part.get("type") == "text"]
        try:
            content = json.loads("\n".join(parts))
        except (ValueError, TypeError) as error:
            raise ProbeError(name + " did not return JSON object evidence") from error
    if not isinstance(content, dict) or content.get("error") or content.get("success") is False:
        raise ProbeError(name + " returned an unsuccessful response")
    return content


async def confirm_godot_project(session, tools, project):
    expected = project.resolve(strict=True)
    if not (expected / "project.godot").is_file():
        raise ProbeError("The selected directory must contain project.godot")
    if (tools.get("get_project_info", {}).get("annotations") or {}).get("readOnlyHint") is not True:
        raise ProbeError("The server has no read-only Godot project identity tool")
    result = await call_object(session, tools, "get_project_info", {})
    path = result.get("project_path")
    if not isinstance(path, str) or not Path(path).is_absolute() or Path(path).resolve() != expected:
        raise ProbeError("The editor reported a different project directory")
    if not all(isinstance(result.get(key), str) and result[key] for key in ("project_name", "godot_version")):
        raise ProbeError("Godot project identity is incomplete")
    return {key: result.get(key) for key in ("project_name", "project_path", "main_scene", "godot_version")}


async def probe(args, token):
    async with editor_session(args.url, args.timeout, token) as session:
        info, tools = await discover_tools(session)
        missing = sorted(set(args.expect_tool) - set(tools))
        if missing:
            raise ProbeError("Missing expected tools " + ", ".join(missing))
        project = await confirm_godot_project(session, tools, args.godot_project) if args.godot_project else None
        return {"ok": True, "scope": "project-identity" if project else "tool-discovery",
                "endpoint": args.url, "sdk": version("mcp"), "server": info.get("serverInfo"),
                "protocol": info.get("protocolVersion"), "tool_count": len(tools), "tool_names": sorted(tools),
                "schemas_sha256": sha256(json.dumps(tools, sort_keys=True).encode()).hexdigest(),
                "project": project, "writes": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="Explicit local Streamable HTTP endpoint")
    parser.add_argument("--expect-tool", action="append", default=[])
    parser.add_argument("--godot-project", type=Path, help="Confirm the running editor is attached to this directory")
    parser.add_argument("--bearer-env", help="Environment variable holding an optional bearer token")
    parser.add_argument("--timeout", type=float, default=15.0)
    args = parser.parse_args()
    try:
        loopback_url(args.url)
        if not 1 <= args.timeout <= 60:
            raise ProbeError("Choose a timeout from 1 to 60 seconds")
        token = os.environ.get(args.bearer_env) if args.bearer_env else None
        if args.bearer_env and not token:
            raise ProbeError("The selected bearer-token environment variable is unset")
        result = asyncio.run(asyncio.wait_for(probe(args, token), args.timeout))
    except Exception as error:
        while len(getattr(error, "exceptions", ())) == 1:
            error = error.exceptions[0]
        result = {"ok": False, "error": str(error) if isinstance(error, ProbeError) else type(error).__name__}
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
