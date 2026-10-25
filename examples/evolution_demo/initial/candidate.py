"""Deliberately imperfect UI feedback; all fatal preservation rules still hold.

run_demo copies the original protocol implementation beside this file as
protocol.py, making the frozen candidate tree independently executable.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from protocol import respond

request = json.load(sys.stdin)
response = respond(request)
if request["kind"] == "game" and request["mode"] == "management":
    if response["state"]["feedback"] == "Insufficient resources":
        response["state"]["feedback"] = "Action unavailable"
json.dump(response, sys.stdout, allow_nan=False)
sys.stdout.write("\n")
