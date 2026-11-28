import hashlib
import json
import os
import platform
import sys
import tempfile
from pathlib import Path


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".writing-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(canonical(value) + "\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def require_colab():
    # A guard against accidentally benchmarking on the developer laptop, not attestation.
    if "google.colab" not in sys.modules:
        import importlib.util
        try:
            installed = importlib.util.find_spec("google.colab") is not None
        except (ImportError, ModuleNotFoundError, ValueError):
            installed = False
        # SDK subprocesses can use a different IPython version. Importing
        # google.colab would initialize its shell and fail before the SDK starts.
        if not installed:
            raise RuntimeError("Execute experiments in Google Colab, as requested by the author")
    if not Path("/content").exists():
        raise RuntimeError("Expected a Colab /content workspace")


def source_manifest(root):
    root = Path(root)
    paths = []
    for directory in ("src", "tests", "configs", "notebooks", "scripts"):
        paths.extend((root / directory).rglob("*"))
    paths.extend(root / name for name in ("pyproject.toml", "requirements-colab.txt"))
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(paths) if p.is_file() and "__pycache__" not in p.parts
            and not any(part.endswith('.egg-info') for part in p.parts)}


def platform_record():
    return {"python": sys.version, "platform": platform.platform()}
