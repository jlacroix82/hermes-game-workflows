import time
import os
import sys
import secrets
import asyncio
import subprocess
import aiohttp
from playwright.sync_api import sync_playwright


async def test_websocket(token: str, port: int = 18739):
    url = f"ws://127.0.0.1:{port}/play"
    origin = f"http://127.0.0.1:{port}"

    # Bad origin should be rejected with 403
    try:
        async with aiohttp.ClientSession() as session:
            async with session.ws_connect(url, origin="http://evil.example.com") as ws:
                raise AssertionError("bad origin accepted")
    except aiohttp.ClientResponseError as e:
        assert e.status == 403, f"Expected 403, got {e.status}"

    # Invalid token: first text message should get auth_error
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect(url, headers={"Origin": origin}) as ws:
            await ws.send_str("invalid_token_xyz")
            msg = await ws.receive()
            data = msg.data if isinstance(msg.data, str) else msg.data.decode()
            assert "auth_error" in data, f"Expected auth_error, got {data}"

    # Valid token: send plain text first, then invalid axis x=2 => type error
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect(url, headers={"Origin": origin}) as ws:
            await ws.send_str(token)
            # Wait for connection acknowledgment or just proceed
            await ws.send_json({"x":2,"z":0})
            msg = await ws.receive()
            data = msg.data if isinstance(msg.data, str) else msg.data.decode()
            assert "type_error" in data.lower() or "error" in data.lower(), \
                f"Expected type error, got {data}"

    # Valid token + valid JSON {x:1, z:0, reset:true} => binary JPEG
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect(url, headers={"Origin": origin}) as ws:
            await ws.send_str(token)
            await ws.send_json({"x": 1, "z": 0, "reset": True})
            msg = await ws.receive()
            assert msg.type == aiohttp.WSMsgType.BINARY, \
                f"Expected binary JPEG, got type {msg.type}"
            assert msg.data[:2] == b'\xff\xd8', "Not a valid JPEG header"


def test_browser(token: str, port: int = 18739):
    url = f"http://127.0.0.1:{port}"
    chrome_path = os.environ["PIER_CHROME"]

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=chrome_path,
            headless=True
        )
        page = browser.new_page()
        failures = []
        page.on("pageerror", lambda err: failures.append(err))

        # Navigate with token in hash fragment (never log the token)
        page.goto(f"{url}/#{token}")

        # Wait for frame element to have naturalWidth > 0
        page.wait_for_function(
            "document.querySelector('#frame') && document.querySelector('#frame').naturalWidth > 0",
            timeout=10000
        )

        # Hash should be cleared after connection
        page.wait_for_function("window.location.hash === '' || window.location.hash === '#'", timeout=5000)

        # Click #reset-btn
        page.click("#reset-btn")

        # Hold ArrowRight for 500ms
        time.sleep(.35)
        page.keyboard.down("ArrowRight")
        time.sleep(.5)
        page.keyboard.up("ArrowRight")

        # Verify changed position via bridge call
        from bridge import call
        page.close()
        time.sleep(.5)

        result = call()
        assert result["x"] > -4.35, f"Expected x > -5, got {result}"

        browser.close()
        assert not failures, failures
        return result


def main():
    token = secrets.token_urlsafe(24)
    env = os.environ.copy()
    env["PIER_TOKEN"] = token

    proc = subprocess.Popen(
        [sys.executable, "remote.py"],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    try:
        time.sleep(1)
        assert proc.poll() is None
        # Run async WebSocket tests
        asyncio.run(test_websocket(token))

        # Run browser test
        result = test_browser(token)

        print(f"Result: x={result['x']}, test passed")
    finally:
        proc.terminate()
        _, errors = proc.communicate(timeout=4)
        assert not errors, errors.decode()


if __name__ == "__main__":
    main()
