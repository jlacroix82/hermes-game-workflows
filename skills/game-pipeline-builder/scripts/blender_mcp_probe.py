#!/usr/bin/env python3
"""Optional read-only MCP bridge probe; a successful probe is not Blender asset acceptance."""
import argparse
import asyncio
import hashlib
import json
from pathlib import Path
import platform
import re
import shutil
import socket
import sys
import tempfile
import time

def load_spec(path):
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(spec, dict) or set(spec) - {"command", "args", "cwd", "env"}:
        raise ValueError("Server spec must contain only command, args, cwd and env")
    if not isinstance(spec.get("command"), str) or not spec["command"].strip():
        raise ValueError("command must name an existing executable")
    if not isinstance(spec.get("args"), list) or not all(isinstance(x, str) for x in spec["args"]):
        raise ValueError("args must be a list of strings")
    if "cwd" in spec and (not isinstance(spec["cwd"], str) or not Path(spec["cwd"]).is_dir()):
        raise ValueError("cwd must be an existing directory")
    if "env" in spec and (not isinstance(spec["env"], dict) or
                          not all(isinstance(k, str) and isinstance(v, str) for k, v in spec["env"].items())):
        raise ValueError("env must map strings to strings")
    command = shutil.which(spec["command"])
    if not command or Path(command).stem.lower() in {"uvx", "npx", "npm", "pip", "pip3", "uv"}:
        raise ValueError("Use an existing server executable, not an auto-install launcher")
    return spec

def recognized_scene(text):
    try:
        scene = json.loads(text)
    except json.JSONDecodeError:
        return bool(re.search(r"^Scene .+? \| (?:empty \||.*\b[1-9]\d* [A-Z_]+\b)", text))
    if not isinstance(scene, dict):
        return False
    count = scene.get("object_count", scene.get("objects_count"))
    if isinstance(count, int) and not isinstance(count, bool):
        return count >= 0
    return isinstance(scene.get("objects"), (list, dict))

async def probe(spec, out, seconds, save, stderr):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from mcp.types import PaginatedRequestParams
    from importlib.metadata import version
    from jsonschema import validate
    from datetime import timedelta
    sdk_version = version("mcp"); major = int(sdk_version.split(".", 1)[0])
    if major not in (1, 2):
        raise ValueError("Unsupported MCP SDK major version")
    save("sdk.json", {"version": sdk_version, "compatibility_branch": major})
    timeout = seconds if major == 2 else timedelta(seconds=seconds)
    async with stdio_client(StdioServerParameters(**spec), errlog=stderr) as streams:
        async with ClientSession(*streams, read_timeout_seconds=timeout) as session:
            save("initialize.json", (await session.initialize()).model_dump(mode="json", by_alias=True))
            tools, cursor = {}, None
            for _ in range(20):
                page = await session.list_tools(params=PaginatedRequestParams(cursor=cursor)) if cursor else await session.list_tools()
                for tool in page.tools:
                    if tool.name in tools:
                        raise ValueError("Duplicate tool name during discovery")
                    tools[tool.name] = tool.model_dump(mode="json", by_alias=True)
                cursor = page.model_dump(mode="json", by_alias=True).get("nextCursor")
                if not cursor:
                    break
            else:
                raise ValueError("Tool discovery exceeded the bounded page count")
            save("tools.json", tools)
            save("tools-unredacted-sha256.json", {"sha256": hashlib.sha256(json.dumps(tools, sort_keys=True).encode()).hexdigest()})
            for name in ("get_addon_status", "get_scene_info"):
                if name not in tools:
                    raise ValueError("Required read-only tool missing: " + name)
                validate({}, tools[name]["inputSchema"])
            for name in ("get_addon_status", "get_scene_info"):
                result = await session.call_tool(name, arguments={})
                payload = result.model_dump(mode="json", by_alias=True)
                save(name + ".json", payload)
                text = "\n".join(c.text for c in result.content if c.type == "text").strip()
                if payload.get("isError") or not text or re.match(r"(?i)(error\b|could not\b)", text):
                    raise ValueError("Tool failed or returned no text: " + name)
                try:
                    decoded = json.loads(text)
                except json.JSONDecodeError:
                    decoded = None
                if isinstance(decoded, dict) and (decoded.get("error") or decoded.get("isError") is True or
                        decoded.get("success") is False or decoded.get("status") in ("error", "failed")):
                    raise ValueError("Tool returned an error payload: " + name)
                if name == "get_scene_info" and not recognized_scene(text):
                    raise ValueError("Scene response is not recognizable object evidence")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server-spec", required=True)
    parser.add_argument("--out", required=True, help="New evidence directory; never overwritten")
    parser.add_argument("--timeout", type=float, default=30, help="Overall probe seconds, 1..120")
    args = parser.parse_args()
    try:
        if not 1 <= args.timeout <= 120:
            raise ValueError("timeout must be between 1 and 120 seconds")
        spec = load_spec(args.server_spec)
        out = Path(args.out).absolute()
        out.mkdir(parents=True, exist_ok=False)
    except (ValueError, OSError) as exc:
        print(type(exc).__name__ + ": probe refused before server spawn", file=sys.stderr)
        return 2
    secrets = sorted((v for v in spec.get("env", {}).values() if v), key=len, reverse=True)
    def redact(value):
        if isinstance(value, str):
            for secret in secrets:
                value = value.replace(secret, "[REDACTED]")
        if isinstance(value, dict):
            return {redact(k): redact(v) for k, v in value.items()}
        return [redact(v) for v in value] if isinstance(value, list) else value
    def save(name, value):
        with (out / name).open("x", encoding="utf-8") as handle:
            clean = value if name == "tools-unredacted-sha256.json" else redact(value)
            handle.write(json.dumps(clean, ensure_ascii=False) + "\n")
    save("scope.json", {"host": socket.gethostname(), "platform": platform.platform(),
         "python": sys.version.split()[0], "command": spec["command"], "cwd": spec.get("cwd"),
         "env_names": sorted(spec.get("env", {})), "timeout_seconds": args.timeout,
         "scope": "read-only schema discovery, addon status and scene query only; empty scenes are valid",
         "limitations": "No mutation, code execution, rendering, images, export or asset acceptance",
         "redaction": "Supplied env values redacted; separate hash covers original tool schemas"})
    started, passed, error = time.monotonic(), False, None
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as stderr:
        try:
            asyncio.run(asyncio.wait_for(probe(spec, out, args.timeout, save, stderr), args.timeout))
            passed = True
        except Exception as exc:
            leaves, pending = [], [exc]
            while pending:
                item = pending.pop()
                children = getattr(item, "exceptions", ())
                pending.extend(reversed(children)) if children else leaves.append(type(item).__name__ + ": " + str(item))
            error = " | ".join(leaves)
        finally:
            stderr.seek(0)
            save("server-stderr.json", {"stderr": stderr.read()})
    save("receipt.json", {"passed": passed, "elapsed_seconds": time.monotonic() - started,
                          "error": error, "scope": "read-only MCP connectivity; not asset acceptance"})
    print(json.dumps({"passed": passed, "evidence": str(out)}))
    return 0 if passed else 1

if __name__ == "__main__":
    sys.exit(main())
