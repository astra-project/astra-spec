"""Request stage.inner.output8#u1 directly from the repository root."""

import json
from pathlib import Path

stage = Path("stage/inner")
assert json.loads((stage / "results/u1/output8.json").read_bytes()) == "a"
record = json.loads((stage / ".astra/records/u1/output8.json").read_bytes())
assert record["address"] == "output8#u1"
