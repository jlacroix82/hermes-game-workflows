"""Measured full-chat context admission. No model, network or tokenizer loading.

The caller owns the trusted counter adapter and current served-model discovery.
Bytes bound I/O only: they are never converted into an estimated token count.
"""
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
from typing import Callable

MAX_FILE_BYTES = 256 * 1024
MAX_READ_BYTES = 2 * 1024 * 1024
MAX_REQUEST_BYTES = 4 * 1024 * 1024
ROLES = {"native-preload", "selected-reference", "task", "dependency", "history", "provenance-only"}
HEX = re.compile(r"[a-f0-9]{64}\Z")


class BudgetError(ValueError):
    pass


def _require(condition, message):
    if not condition:
        raise BudgetError(message)


def _integer(value, name, minimum=0):
    _require(type(value) is int and value >= minimum, name + " must be a whole integer, not bool")
    return value


def _plain(path):
    path = Path(path)
    _require(path.is_absolute() and ".." not in path.parts, "Absolute ordinary path required")
    for item in (path, *path.parents):
        info = item.lstat()
        _require(not item.is_symlink() and not getattr(info, "st_file_attributes", 0) & 0x400,
                 "Linked/reparse read path refused")
    return path.resolve(strict=True)


def _json_bytes(value):
    def visit(item, depth=0):
        _require(depth <= 64, "JSON nesting exceeds bound")
        if item is None or type(item) in (str, bool, int):
            return
        if type(item) is float:
            _require(math.isfinite(item), "Nonfinite JSON number")
            return
        _require(type(item) in (dict, list), "Only ordinary JSON values are supported")
        if type(item) is dict:
            _require(all(type(key) is str for key in item), "JSON keys must be strings")
            for child in item.values():
                visit(child, depth + 1)
        else:
            for child in item:
                visit(child, depth + 1)
    visit(value)
    try:
        raw = json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
    except (UnicodeError, ValueError) as exc:
        raise BudgetError("Invalid UTF-8 JSON envelope") from exc
    _require(len(raw) <= MAX_REQUEST_BYTES, "JSON envelope exceeds byte I/O bound")
    return raw


def request_sha256(request):
    """Fingerprint the complete request, including tools and ordered messages.

    Dictionary insertion order is retained: a chat template may serialize tools.
    This encoding is a fingerprint, never a claim that JSON bytes equal tokens.
    """
    return hashlib.sha256(_json_bytes(request)).hexdigest()


@dataclass(frozen=True)
class ReadFile:
    path: str
    role: str
    sha256: str
    bytes: int
    text: str


@dataclass(frozen=True)
class ReadSet:
    root: Path
    files: tuple[ReadFile, ...]

    def provenance(self):
        return [{"path": f.path, "role": f.role, "sha256": f.sha256, "bytes": f.bytes} for f in self.files]

    def sha256(self):
        return hashlib.sha256(_json_bytes(self.provenance())).hexdigest()

    def verify(self):
        actual = freeze_read_set(self.root, [{"path": f.path, "role": f.role, "sha256": f.sha256} for f in self.files])
        _require(actual.files == self.files, "Frozen read set changed")


def freeze_read_set(root, specifications):
    """Load exact raw-SHA-bound UTF-8 files; return their actual prompt text."""
    root = _plain(root)
    _require(root.is_dir(), "Read root must be a directory")
    _require(type(specifications) in (list, tuple) and 1 <= len(specifications) <= 64, "Bounded exact read list required")
    seen_paths, seen_files, result, total = set(), set(), [], 0
    for spec in specifications:
        _require(type(spec) is dict and set(spec) == {"path", "role", "sha256"}, "Exact path/role/SHA read schema required")
        name = spec["path"]
        _require(type(name) is str and name and "\\" not in name and ":" not in name and
                 not PurePosixPath(name).is_absolute() and all(p not in ("", ".", "..") for p in name.split("/")),
                 "Portable contained read path required")
        _require(type(spec["role"]) is str and spec["role"] in ROLES and type(spec["sha256"]) is str and HEX.fullmatch(spec["sha256"]), "Read role/SHA invalid")
        path = _plain(root / name)
        _require(path.is_relative_to(root) and path.is_file() and path not in seen_paths, "Duplicate or non-file read")
        info = path.stat()
        identity = (info.st_dev, info.st_ino)
        _require(not info.st_ino or identity not in seen_files, "Duplicate physical read/hardlink")
        _require(1 <= info.st_size <= MAX_FILE_BYTES, "Read file exceeds byte I/O bound or is empty")
        # Bounded read even if a file grows between stat and open.
        with path.open("rb") as stream:
            raw = stream.read(MAX_FILE_BYTES + 1)
        total += len(raw)
        _require(1 <= len(raw) <= MAX_FILE_BYTES and total <= MAX_READ_BYTES, "Read set exceeds byte I/O bound")
        _require(hashlib.sha256(raw).hexdigest() == spec["sha256"], "Frozen read SHA mismatch")
        try:
            text = raw.decode("utf-8", errors="strict")
        except UnicodeError as exc:
            raise BudgetError("Read file is not UTF-8") from exc
        seen_paths.add(path)
        if info.st_ino:
            seen_files.add(identity)
        result.append(ReadFile(name, spec["role"], spec["sha256"], len(raw), text))
    return ReadSet(root, tuple(result))


@dataclass(frozen=True)
class TokenizerIdentity:
    model_id: str
    tokenizer_id: str
    chat_template_sha256: str | None
    counter_provenance: str
    counter_kind: str = "local-template"
    counter_contract_sha256: str | None = None

    def record(self):
        value = dict(self.__dict__)
        for field in ("model_id", "tokenizer_id", "counter_provenance"):
            _require(type(value[field]) is str and 1 <= len(value[field]) <= 512 and value[field].strip() == value[field], "Tokenizer identity/provenance missing")
        _require(self.counter_kind in ("local-template", "live-service"), "Unknown counter identity kind")
        for digest in (self.chat_template_sha256, self.counter_contract_sha256):
            _require(digest is None or type(digest) is str and HEX.fullmatch(digest), "Counter/template SHA invalid")
        if self.counter_kind == "local-template":
            _require(self.chat_template_sha256 is not None, "Actual local chat-template SHA required")
        else:
            _require(self.counter_contract_sha256 is not None, "Actual live counter API-contract SHA required")
        return value


@dataclass(frozen=True)
class BudgetLimits:
    configured_context_tokens: int
    served_context_tokens: int | None
    advertised_context_tokens: int | None
    output_reserve_tokens: int
    history_reserve_tokens: int = 0
    safety_margin_tokens: int = 256

    def validate(self):
        _integer(self.configured_context_tokens, "configured context", 1)
        for field in ("served_context_tokens", "advertised_context_tokens"):
            value = getattr(self, field)
            if value is not None:
                _integer(value, field, 1)
                _require(self.configured_context_tokens <= value, "Context mismatch: configured context exceeds " + field)
        _integer(self.output_reserve_tokens, "output reserve", 1)
        _integer(self.history_reserve_tokens, "additional history reserve")
        _integer(self.safety_margin_tokens, "safety margin")


def _bound_request(reads, request, identity):
    reads.verify()
    _require(type(request) is dict and request.get("model") == identity.model_id, "Request/model identity mismatch")
    messages = request.get("messages")
    _require(type(messages) is list and messages and all(type(m) is dict and type(m.get("role")) is str for m in messages), "Complete actual chat messages required")
    def strings(value):
        if type(value) is str:
            yield value
        elif type(value) is dict:
            for child in value.values():
                yield from strings(child)
        elif type(value) is list:
            for child in value:
                yield from strings(child)
    fingerprint = request_sha256(request)  # Validate bounds/depth before walking.
    contents = [text for message in messages for text in strings(message.get("content"))]
    _require(any(f.role != "provenance-only" for f in reads.files), "At least one actual embedded component required")
    _require(all(f.role == "provenance-only" or any(f.text in text for text in contents) for f in reads.files), "Declared read text missing/truncated in actual messages")
    names = [name for name in ("max_tokens", "max_completion_tokens") if name in request]
    _require(len(names) == 1, "Exactly one actual request output-token limit required")
    output = _integer(request[names[0]], "request output-token limit", 1)
    identity.record()
    return fingerprint, output


def measure_request(reads: ReadSet, request: dict, identity: TokenizerIdentity,
                    counter: Callable[[dict], int]):
    """Explicit trusted adapter call; it must tokenize the actual full template.

    The adapter receives a detached complete request, including special tokens,
    tools, native preload, references, task, dependencies and existing history.
    It must not approximate, drop fields, generate a response or load an LLM.
    """
    fingerprint, _ = _bound_request(reads, request, identity)
    supplied = deepcopy(request)
    count = _integer(counter(supplied), "measured prompt tokens")
    _require(request_sha256(supplied) == fingerprint and request_sha256(request) == fingerprint, "Counter mutated the measured request")
    reads.verify()
    return {"schema_version": 1, "status": "verified-full-chat-envelope-count",
            "request_sha256": fingerprint, "read_set_sha256": reads.sha256(),
            "identity": identity.record(), "prompt_tokens": count}


def assess_budget(reads: ReadSet, request: dict, identity: TokenizerIdentity, limits: BudgetLimits,
                  *, measurement=None, trusted_measurement=False):
    """No verified count/current served context -> plan-only; never admit inference."""
    fingerprint, output = _bound_request(reads, request, identity)
    limits.validate()
    _require(output == limits.output_reserve_tokens, "Output reserve differs from actual request limit")
    _require(output + limits.history_reserve_tokens + limits.safety_margin_tokens <= limits.configured_context_tokens,
             "Output/history/margin reserves already exceed context")
    result = {"status": "plan-only-token-count-unavailable", "admit_inference": False,
              "request_sha256": fingerprint, "read_set_sha256": reads.sha256(),
              "read_set": reads.provenance(), "identity": identity.record(), "limits": dict(limits.__dict__),
              "prompt_tokens": None, "total_reserved_tokens": None}
    result["counter_scope"] = ("Pinned local tokenizer/template adapter" if identity.counter_kind == "local-template"
                               else "Trusted live per-request counter; service-managed tokenizer/template asset hashes may be unavailable")
    if measurement is None:
        return result
    fields = {"schema_version", "status", "request_sha256", "read_set_sha256", "identity", "prompt_tokens"}
    _require(type(measurement) is dict and set(measurement) == fields and type(measurement["schema_version"]) is int and measurement["schema_version"] == 1, "Exact token-count receipt schema required")
    _require(measurement["request_sha256"] == fingerprint and measurement["read_set_sha256"] == reads.sha256() and measurement["identity"] == identity.record(), "Count receipt request/read-set/tokenizer identity mismatch")
    _require(measurement["status"] in ("verified-full-chat-envelope-count", "unverified"), "Unknown count receipt status")
    if measurement["status"] == "unverified" and measurement["prompt_tokens"] is None:
        result["status"] = "plan-only-token-count-unverified"
        return result
    count = _integer(measurement["prompt_tokens"], "measured prompt tokens")
    if measurement["status"] != "verified-full-chat-envelope-count" or trusted_measurement is not True:
        result["status"] = "plan-only-token-count-unverified"
        return result
    result["prompt_tokens"] = count
    total = count + output + limits.history_reserve_tokens + limits.safety_margin_tokens
    result["total_reserved_tokens"] = total
    _require(total <= limits.configured_context_tokens, "Measured context budget overflow")
    if limits.served_context_tokens is None:
        result["status"] = "plan-only-served-context-unverified"
        return result
    result.update(status="admitted-measured", admit_inference=True,
                  remaining_tokens=limits.configured_context_tokens - total)
    return result


def measure_then_admit(reads: ReadSet, request: dict, identity: TokenizerIdentity,
                       limits: BudgetLimits, counter: Callable[[dict], int] | None = None):
    """Preferred worker entry: explicit trusted adapter, then bound assessment.

    No adapter means a plan-only decision. This never calls an inference model.
    """
    preflight = assess_budget(reads, request, identity, limits)
    if counter is None:
        return preflight
    receipt = measure_request(reads, request, identity, counter)
    decision = assess_budget(reads, request, identity, limits,
                             measurement=receipt, trusted_measurement=True)
    decision["measurement"] = receipt
    return decision
