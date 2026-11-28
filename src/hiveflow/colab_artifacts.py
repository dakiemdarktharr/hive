"""Embed a lossless evidence ZIP in the saved notebook without new Drive permissions."""
import base64
import hashlib
import shutil
from pathlib import Path
from .common import require_colab


def embed_evidence(directory):
    require_colab()
    from IPython.display import display
    directory = Path(directory)
    archive = shutil.make_archive(str(directory.parent / (directory.name + '-archive')), 'zip', directory)
    data = Path(archive).read_bytes()
    payload = {"artifact": "hiveflow-evidence.zip", "encoding": "base64",
               "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
               "payload": base64.b64encode(data).decode()}
    display({"application/json": payload,
             "text/plain": f"HiveFlow evidence archive: {len(data)} bytes, SHA256 {payload['sha256']}"}, raw=True)
    return {k: v for k, v in payload.items() if k != "payload"}
