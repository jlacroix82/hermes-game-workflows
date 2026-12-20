# Pier 07 • a local integration trial

A courier crosses an industrial harbor to reach the cyan pad. This is a small test scene for five connected workflows. It has no model dependency at runtime.

## Run on a dedicated Linux GPU worker

Use Bash, flock, timeout, Blender with glTF export, Godot 4.8 with Vulkan, Xvfb, xauth, FFmpeg with libx264 and Python 3 with aiohttp and Playwright Chromium. The tested worker used Blender 4.0.2, Python 3.12 and an NVIDIA GB10. Set GODOT to the absolute executable path if it differs from ~/.local/bin/godot. Set PIER_CHROME to the Playwright chrome executable if detection fails. PIER_BIN selects the directory containing the Python interpreter with those packages (default /usr/bin). Keep Blender on its compatible system Python.

    bash run.sh

The first line gives the private evidence directory. Use a fresh absolute PIER_OUTPUT for each run. The runner serializes this fixture per user and copies the project to temporary storage. It retains scratch files for debugging. Read assets.log, import.log, gpu.log, report.json and replay.mp4. Preserve failing logs. Blender may report missing optional Draco support. This trial exports uncompressed meshes.

## Try it interactively

On the worker run the following in a private terminal.

    bash run.sh serve

Read the short-lived link from the printed file path. From a client with SSH access, forward the same port and open that link locally. Keep the fragment out of chat, logs and screenshots.

    ssh -N -L 127.0.0.1:18739:127.0.0.1:18739 user@worker

Use arrows or the directional buttons and R to reset. The viewer streams JPEGs over a single loopback WebSocket. The link can be reused until the session ends after three minutes. Do not expose this port publicly. The simulation advances on received commands, so latency affects play speed. This is a debug viewer with no audio.

## Adapt the five parts

1. Use bridge.call with a single producer and an isolated PIER_MAIL. The transport accepts bounded steps and returns game state after optional frame capture. A scene reload keeps the Godot process. Changed scripts or imported assets require a new run.
2. courier.py builds a seven-joint robot and maps local X rotations in degrees to its limbs. Pass a JSON array after Blender's -- separator. Each row contains frame, left arm, right arm, left thigh and right thigh. The last pose closes the loop. See assets_check.py for the second motion. This is a fixed joint mapping, with no arbitrary skeleton solver.
3. harbor.py takes an integer seed and emits scenery. Reserve the walkable volume before placing meshes. Only the two gameplay barriers have obstacle physics.
4. verify.py checks diagonal speed, bounds, blocking, completion and frozen terminal position. It compares x, z, hits and win state at 70 samples across reload in one process. Video encodes two simulation steps per frame at 30 fps. Animation phase and pixel equality are outside the comparison.
5. webcheck.py checks rejection of incorrect origins, credentials and axes, a JPEG response and Chromium keyboard movement. It fails on viewer exceptions and server stderr. Device touch, SSH transport and WAN latency need separate validation.

## What the trial caught

The generated checker initially invented its own harbor. It now imports the production generator and tests 32 seeds twice. Two real GLBs must have identical joint names and changed binary rotation samples for at least four channels. The browser originally reported success while the server raised a disconnect exception. The harness now checks both ends. The first agent-run export failed when an inherited Python environment broke Blender's ctypes import. Repeating the run inside Hermes after isolating those paths exercised the actual deployment environment.
