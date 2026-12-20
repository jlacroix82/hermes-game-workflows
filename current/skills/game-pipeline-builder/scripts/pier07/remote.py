#!/usr/bin/env python3
"""Remote playtest relay - loopback-only WebSocket server for Godot game control."""

import asyncio
import os
import secrets
from pathlib import Path
from typing import Any, Dict, Optional

import aiohttp
from aiohttp import web
import json


# Global state: single viewer enforcement
_active_viewer: Optional[web.WebSocketResponse] = None
_auth_token: Optional[str] = None
_origin: str = "http://127.0.0.1:18739"

# HTML template with embedded JS for touch controls and frame rendering
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pier 07 - Remote Playtest</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: system-ui, sans-serif;
            background: #1a1a1a;
            color: #e0e0e0;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 20px;
            min-height: 100vh;
        }
        h1 { margin-bottom: 20px; font-size: 1.5em; color: #ff8844; }
        #status {
            margin: 10px 0;
            padding: 10px 20px;
            background: #2a2a2a;
            border-radius: 6px;
            font-weight: 500;
        }
        #status.connected { border-left: 4px solid #4ade80; }
        #status.disconnected { border-left: 4px solid #f87171; }
        #frame-container {
            position: relative;
            margin: 20px 0;
            border: 2px solid #3a3a3a;
            border-radius: 8px;
            overflow: hidden;
            background: #0a0a0a;
        }
        #frame {
            display: block;
            max-width: 100%;
            height: auto;
        }
        .controls {
            display: grid;
            grid-template-columns: repeat(3, 80px);
            gap: 10px;
            margin: 20px 0;
        }
        .control-btn {
            width: 80px;
            height: 80px;
            border: none;
            border-radius: 8px;
            background: #3a3a3a;
            color: #e0e0e0;
            font-size: 1.2em;
            cursor: pointer;
            transition: background 0.15s;
            user-select: none;
        }
        .control-btn:hover { background: #4a4a4a; }
        .control-btn:active { background: #5a5a5a; }
        .control-btn.pressed { background: #ff8844; color: #1a1a1a; }
        #btn-up { grid-column: 2; }
        #btn-left { grid-column: 1; grid-row: 2; }
        #btn-right { grid-column: 3; grid-row: 2; }
        #btn-down { grid-column: 2; grid-row: 2; }
        #reset-btn {
            grid-column: span 3;
            width: 100%;
            height: 50px;
            background: #dc2626;
            margin-top: 10px;
        }
        #reset-btn:hover { background: #b91c1c; }
        .keyboard-hint {
            margin-top: 20px;
            font-size: 0.9em;
            color: #888;
            text-align: center;
        }
    </style>
</head>
<body>
    <h1>PIER 07 — Remote Playtest</h1>
    <div id="status" class="disconnected">Disconnected</div>

    <div id="frame-container">
        <img id="frame" alt="Game frame">
    </div>

    <div class="controls">
        <button id="btn-up" class="control-btn" data-key="ArrowUp">↑</button>
        <button id="btn-left" class="control-btn" data-key="ArrowLeft">←</button>
        <button id="btn-right" class="control-btn" data-key="ArrowRight">→</button>
        <button id="btn-down" class="control-btn" data-key="ArrowDown">↓</button>
        <button id="reset-btn">RESET (R)</button>
    </div>

    <div class="keyboard-hint">
        Keyboard: Arrow keys to move, R to reset<br>
        Token is read from URL hash (#token) — never sent in query string
    </div>

    <script>
        (function() {
            'use strict';

            const TOKEN_HASH_INDEX = 1; // location.hash.slice(1) removes '#'
            let ws = null;
            let timer;
            let lastFrameTime = 0;
            const FRAME_INTERVAL_MS = 1000 / 12; // Throttle to max 12 fps

            // Held inputs state
            const heldKeys = new Set();

            // Get token from URL hash fragment (never expose in query)
            function getToken() {
                return window.location.hash.slice(TOKEN_HASH_INDEX);
            }

            // Clear hash after reading to prevent leakage via clipboard/history
            function clearHash() {
                if (window.location.hash) {
                    history.replaceState(null, document.title, window.location.pathname + window.location.search);
                }
            }

            // Update connection status display
            function updateStatus(status, className) {
                const el = document.getElementById('status');
                el.textContent = status;
                el.className = className;
            }

            // Render binary JPEG frame
            function renderFrame(buffer) {
                const blob = new Blob([buffer], { type: 'image/jpeg' });
                const url = URL.createObjectURL(blob);
                const img = document.getElementById('frame');

                // Clean up previous object URL
                if (img.src && img.src.startsWith('blob:')) {
                    URL.revokeObjectURL(img.src);
                }

                img.src = url;
                img.onload = () => URL.revokeObjectURL(url);
            }

            // Send input message to server
            let pending=false, queuedReset=false;
            async function sendInput(x, z, reset = false) {
                if (!ws || ws.readyState !== WebSocket.OPEN) return;
                if (pending) { queuedReset ||= reset; return; }
                pending=true; reset ||= queuedReset; queuedReset=false;

                try {
                    ws.send(JSON.stringify({ x, z, reset }));
                } catch (err) {
                    console.error('Failed to send input:', err);
                }
            }

            // Handle keyboard events
            function handleKeyDown(e) {
                if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
                    e.preventDefault();
                    heldKeys.add(e.key);
                    document.querySelector(`[data-key="${e.key}"]`)?.classList.add('pressed');
                    sendNextFrame();
                } else if (e.key === 'r' || e.key === 'R') {
                    e.preventDefault();
                    sendInput(0, 0, true);
                }
            }

            function handleKeyUp(e) {
                if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
                    heldKeys.delete(e.key);
                    document.querySelector(`[data-key="${e.key}"]`)?.classList.remove('pressed');
                }
            }

            // Touch/mouse button handlers
            function setupTouchControls() {
                const buttons = document.querySelectorAll('.control-btn');
                buttons.forEach(btn => {
                    btn.addEventListener('pointerdown', (e) => {
                        btn.setPointerCapture(e.pointerId);
                        e.preventDefault();
                        const key = btn.dataset.key;
                        if (key) {
                            heldKeys.add(key);
                            btn.classList.add('pressed');
                            sendNextFrame();
                        }
                    });

                    btn.addEventListener('pointerup', (e) => {
                        e.preventDefault();
                        const key = btn.dataset.key;
                        if (key) {
                            heldKeys.delete(key);
                            btn.classList.remove('pressed');
                        }
                    });

                    btn.addEventListener('pointercancel', (e) => {
                        const key = btn.dataset.key;
                        if (key) {
                            heldKeys.delete(key);
                            btn.classList.remove('pressed');
                        }
                    });
                });

                document.getElementById('reset-btn').addEventListener('click', () => {
                    sendInput(0, 0, true);
                });
            }

            // Calculate axes from held keys (ArrowUp=-z, ArrowRight=+x per spec)
            function getAxesFromHeldKeys() {
                let x = 0, z = 0;
                if (heldKeys.has('ArrowUp')) z -= 1;
                if (heldKeys.has('ArrowDown')) z += 1;
                if (heldKeys.has('ArrowRight')) x += 1;
                if (heldKeys.has('ArrowLeft')) x -= 1;
                return { x, z };
            }

            // Throttled frame sending loop
            let nextFrameTimeoutId = null;
            function sendNextFrame() {
                if (nextFrameTimeoutId !== null) return; // Already scheduled

                const now = performance.now();
                const timeSinceLastFrame = now - lastFrameTime;

                if (timeSinceLastFrame >= FRAME_INTERVAL_MS) {
                    lastFrameTime = now;
                    const { x, z } = getAxesFromHeldKeys();
                    sendInput(x, z, false);
                } else {
                    nextFrameTimeoutId = setTimeout(() => {
                        nextFrameTimeoutId = null;
                        sendNextFrame();
                    }, FRAME_INTERVAL_MS - timeSinceLastFrame);
                }
            }

            // Connect to WebSocket
            async function connect() {
                const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
                const wsUrl = `${protocol}//${window.location.host}/play`;

                try {
                    ws = new WebSocket(wsUrl); ws.binaryType = 'arraybuffer';

                    ws.onopen = () => {

                        updateStatus('Connected', 'connected');

                        // Send auth token as first message
                        const token = getToken();
                        if (token) {
                            ws.send(token);
                            clearHash(); // Remove token from URL immediately
                        } else {
                            console.warn('No token found in URL hash');
                        }

                        // Start input polling loop
                        timer = setInterval(sendNextFrame, FRAME_INTERVAL_MS);
                    };

                    ws.onmessage = (event) => {
                        pending=false;
                        if (event.data instanceof ArrayBuffer) {
                            renderFrame(event.data);
                        } else {
                            try {
                                const msg = JSON.parse(event.data);
                                if (msg.type === 'auth_error') {
                                    updateStatus('Authentication failed', 'disconnected');
                                    ws.close();
                                }
                            } catch (e) {
                                // Ignore non-JSON messages
                            }
                        }
                    };

                    ws.onerror = (error) => {
                        console.error('WebSocket error:', error);
                        updateStatus('Connection error', 'disconnected');
                    };

                    ws.onclose = () => {
                        clearInterval(timer);
                        updateStatus('Disconnected', 'disconnected');
                    };

                } catch (err) {
                    console.error('Failed to create WebSocket:', err);
                    updateStatus('Connection failed', 'disconnected');
                }
            }

            // Initialize when DOM ready
            if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', init);
            } else {
                init();
            }

            function init() {
                setupTouchControls();
                document.addEventListener('keydown', handleKeyDown);
                document.addEventListener('keyup', handleKeyUp);

                // Clear held inputs on blur/cancel
                window.addEventListener('blur', () => {
                    heldKeys.clear();
                    document.querySelectorAll('.control-btn').forEach(btn => {
                        btn.classList.remove('pressed');
                    });
                });

                connect();
            }
        })();
    </script>
</body>
</html>
"""


def validate_axes(x: Any, z: Any) -> bool:
    """Validate that axes are exactly integers in {-1, 0, 1}."""
    if type(x) is not int or type(z) is not int:
        return False
    if x not in (-1, 0, 1) or z not in (-1, 0, 1):
        return False
    return True


def validate_reset(reset: Any) -> bool:
    """Validate that reset is exactly a boolean."""
    return isinstance(reset, bool)


async def handle_index(request: web.Request) -> web.Response:
    """Serve the HTML page at GET /."""
    return web.Response(text=HTML_TEMPLATE, content_type='text/html')


async def websocket_handler(request: web.Request) -> web.StreamResponse:
    """Handle WebSocket connection at /play with origin validation and authentication."""
    global _active_viewer

    # Validate Origin header against expected value
    origin = request.headers.get('Origin', '')
    if origin != _origin:
        raise web.HTTPForbidden(reason=f"Invalid origin: {origin}")

    # Check if another viewer is already connected (single-viewer policy)
    if _active_viewer is not None:
        raise web.HTTPConflict(reason="Another viewer is already connected")

    ws = web.WebSocketResponse(max_msg_size=256)

    _active_viewer = ws

    try:
        await ws.prepare(request)
        # Wait for first message (must be the auth token within 5 seconds)
        try:
            first_msg = await asyncio.wait_for(ws.receive_str(), timeout=5.0)
        except (asyncio.TimeoutError, TypeError):
            await ws.send_json({"type": "auth_error", "message": "Authentication timeout"})
            await ws.close()
            return ws

        # Validate token using constant-time comparison
        if not first_msg.isascii() or _auth_token is None or not secrets.compare_digest(first_msg, _auth_token):
            await ws.send_json({"type": "auth_error", "message": "Invalid token"})
            await ws.close()
            return ws

        # Main communication loop
        async for msg in ws:
            if msg.type == aiohttp.WSMsgType.TEXT:
                try:
                    data = json.loads(msg.data)
                    if not isinstance(data, dict):
                        await ws.send_json({"type":"error","message":"Expected object"})
                        continue

                    # Extract parameters with defaults
                    x = data.get('x', 0)
                    z = data.get('z', 0)
                    reset = data.get('reset', False)

                    # Validate inputs strictly
                    if not validate_axes(x, z):
                        await ws.send_json({"type": "error", "message": "Invalid axes: must be integers in {-1, 0, 1}"})
                        continue

                    if not validate_reset(reset):
                        await ws.send_json({"type": "error", "message": "Invalid reset: must be boolean"})
                        continue

                    # Reject unexpected keys
                    allowed_keys = {'x', 'z', 'reset'}
                    extra_keys = set(data.keys()) - allowed_keys
                    if extra_keys:
                        await ws.send_json({"type": "error", "message": f"Unexpected keys: {extra_keys}"})
                        continue

                    # Call bridge function asynchronously
                    try:
                        from bridge import call
                        result: Dict[str, Any] = await asyncio.to_thread(
                            call,
                            x=x,
                            z=z,
                            steps=6,
                            reset=reset,
                            capture=True
                        )

                        # Read frame JPEG and send as binary
                        frame_path = Path(os.environ["PIER_MAIL"]) / "frame.jpg"
                        if frame_path.exists():
                            frame_bytes = frame_path.read_bytes()
                            await ws.send_bytes(frame_bytes)
                            await asyncio.sleep(1/12)
                        else:
                            await ws.send_json({"type": "error", "message": "Frame file not found"})

                    except ConnectionResetError:
                        break
                    except Exception as e:
                        await ws.send_json({"type": "error", "message": f"Bridge call failed"})

                except ConnectionResetError:
                    break
                except json.JSONDecodeError:
                    await ws.send_json({"type":"error","message":"Invalid JSON"})

            elif msg.type == aiohttp.WSMsgType.ERROR:
                break

    except ConnectionResetError:
        pass
    finally:
        _active_viewer = None

    return ws


async def start_background_tasks(app: web.Application) -> None:
    """Start any background tasks if needed."""
    pass


async def cleanup_background_tasks(app: web.Application) -> None:
    """Clean up background tasks on shutdown."""
    global _active_viewer
    if _active_viewer and not _active_viewer.closed:
        await _active_viewer.close()


def create_app() -> web.Application:
    """Create and configure the aiohttp application."""
    global _auth_token, _origin

    # Load required environment variables
    _auth_token = os.environ.get("PIER_TOKEN")
    if not _auth_token or len(_auth_token) < 24:
        raise ValueError("PIER_TOKEN environment variable is required")

    _origin = os.environ.get("PIER_ORIGIN", "http://127.0.0.1:18739")

    # Verify PIER_MAIL is set (needed for frame delivery)
    if "PIER_MAIL" not in os.environ:
        raise ValueError("PIER_MAIL environment variable is required")

    app = web.Application()
    app.router.add_get('/', handle_index)
    app.router.add_get('/play', websocket_handler)

    app.on_startup.append(start_background_tasks)
    app.on_cleanup.append(cleanup_background_tasks)

    return app


if __name__ == '__main__':
    app = create_app()
    web.run_app(app, host='127.0.0.1', port=18739)
