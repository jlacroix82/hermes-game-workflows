import json
import os
import random
import threading
import time

_PENDING_LOCK = None


_serial = threading.Lock()
def call(*args, **kwargs):
    with _serial:
        return _call(*args, **kwargs)


def _call(x=0, z=0, steps=0, reset=False, capture=False, reload=False, stop=False):
    """Send a request through the mail directory and wait for reply.

    Parameters:
        x, z: int in {-1, 0, 1} - movement direction
        steps: int in [0, 12] - number of steps
        reset: bool - reset flag
        capture: bool - capture flag
        reload: bool - if True, removes ready file first, waits for it to reappear, returns {}
        stop: bool - if True, sends request without waiting for reply

    Returns:
        dict with reply data (excluding 'id'), or {} for reload/stop cases

    Raises:
        ValueError: on invalid input or existing pending request
        TimeoutError: if no matching reply within 10 seconds
    """
    global _PENDING_LOCK

    # Validate inputs - exact integer checks only
    if not isinstance(x, int) or isinstance(x, bool) or x not in (-1, 0, 1):
        raise ValueError(f"x must be an integer in {{-1, 0, 1}}, got {x!r}")
    if not isinstance(z, int) or isinstance(z, bool) or z not in (-1, 0, 1):
        raise ValueError(f"z must be an integer in {{-1, 0, 1}}, got {z!r}")
    if not isinstance(steps, int) or isinstance(steps, bool) or not (0 <= steps <= 12):
        raise ValueError(f"steps must be an integer in [0, 12], got {steps!r}")

    # Get mail directory from environment
    try:
        mail_dir = os.environ["PIER_MAIL"]
    except KeyError:
        raise RuntimeError("PIER_MAIL environment variable not set")

    request_json = os.path.join(mail_dir, "request.json")
    request_tmp = os.path.join(mail_dir, "request.tmp")

    # For reload case, remove ready file first then wait for its recreation
    if reload:
        ready_path = os.path.join(mail_dir, "ready")
        try:
            os.remove(ready_path)
        except FileNotFoundError:
            pass

    # Check for existing pending request (under lock to prevent races)
    with _get_lock():
        if os.path.exists(request_json):
            raise ValueError("Pending request exists; wait for completion before sending new one")

        # Generate unique ID up to 2^30 inclusive
        req_id = random.randint(0, 2**30)

        # Build request payload
        payload = {
            "id": req_id,
            "x": x,
            "z": z,
            "steps": steps,
            "reset": reset,
            "capture": capture,
            "reload": reload,
            "stop": stop,
        }

        # Atomic write via tmp -> rename
        with open(request_tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f)

        os.replace(request_tmp, request_json)

    # For stop case, return immediately without polling
    if stop:
        return {}

    if reload:
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            if os.path.exists(ready_path):
                # Clean up request after successful completion
                with _get_lock():
                    try:
                        os.remove(request_json)
                    except FileNotFoundError:
                        pass
                return {}
            time.sleep(0.005)

        raise TimeoutError("Reload timed out waiting for ready file (10s)")

    # Normal case: poll for matching reply.json
    reply_path = os.path.join(mail_dir, "reply.json")
    deadline = time.monotonic() + 10.0

    while time.monotonic() < deadline:
        if os.path.exists(reply_path):
            with open(reply_path, "r", encoding="utf-8") as f:
                reply_data = json.load(f)

            # Verify this is the response to our request
            if reply_data.get("id") == req_id:
                # Delete reply file after reading
                os.remove(reply_path)

                # Clean up request under lock
                with _get_lock():
                    try:
                        os.remove(request_json)
                    except FileNotFoundError:
                        pass

                # Return reply without id field
                result = {k: v for k, v in reply_data.items() if k != "id"}
                return result

        time.sleep(0.005)

    raise TimeoutError(f"No matching reply for request {req_id} within 10 seconds")


def _get_lock():
    """Get or create the module-level lock."""
    global _PENDING_LOCK
    if _PENDING_LOCK is None:
        _PENDING_LOCK = threading.Lock()
    return _PENDING_LOCK
