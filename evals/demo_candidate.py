"""Trusted deterministic repair worker; intentionally not an LLM invocation."""
from __future__ import annotations

import json
from pathlib import Path
import sys

GOOD = '''"""Scripted feedback repair demo; original protocol lives beside this file."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from protocol import respond
request = json.load(sys.stdin)
response = respond(request)
{extra}
json.dump(response, sys.stdout, allow_nan=False)
sys.stdout.write("\\n")
'''


def main() -> int:
    if len(sys.argv) != 3:
        raise ValueError("Expected request and fresh result paths")
    request_path, result_path = map(Path, sys.argv[1:])
    if result_path.exists():
        raise FileExistsError("Refusing to overwrite worker evidence")
    request = json.loads(request_path.read_text(encoding="utf-8"))
    source = Path(request["source_dir"]).resolve(strict=True)
    artifact = request["artifact"]
    if artifact != "candidate.py" or source.is_symlink():
        raise ValueError("This demo only repairs its assigned candidate.py")
    extra = ""
    if request["generation"] == 2:
        # A plausible but wrong optimization. No held-out input or answer is
        # read here: unknown future lifetime fields are accidentally discarded.
        extra = ("if request['kind'] == 'game':\n"
                 "    response['save']['lifetime'] = {k: response['save']['lifetime'][k] "
                 "for k in ('runs', 'wins', 'damage_dealt')}")
    (source / artifact).write_text(GOOD.format(extra=extra), encoding="utf-8")
    result = {"schema_version": 1, "status": "complete", "source_dir": str(source), "artifact": artifact}
    with result_path.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, allow_nan=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
