"""Request replay from the repository root after running setup.sh."""
import hashlib
import json
from pathlib import Path

record = json.loads(Path(".astra/records/replay.json").read_text())
expected = b"a\na\n"
assert record["address"] == "replay"
assert record["content_hash"] == "sha256:" + hashlib.sha256(expected).hexdigest()
assert record["size"] == len(expected)
