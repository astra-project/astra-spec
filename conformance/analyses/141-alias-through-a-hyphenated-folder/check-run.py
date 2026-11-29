"""Check that names keep their spelling in results, records and recipe substitutions."""

import hashlib
import json
from pathlib import Path

stage = Path("data-stages/2MASS")
results = [
    (stage, "DR-2/χ²", "χ²#DR-2", b"FAST\n"),
    (stage, "DR-3/χ²", "χ²#DR-3", b"fast\n"),
    (Path("."), "comparison", "comparison", b"FAST\nfast\n"),
]
for folder, name, address, content in results:
    record = json.loads((folder / ".astra/records" / f"{name}.json").read_bytes())
    assert record["address"] == address, name
    digest = hashlib.sha256(content).hexdigest()
    assert record["content_hash"] == f"sha256:{digest}", name
    assert record["size"] == len(content), name
    result = folder / "results" / f"{name}.txt"
    assert result.is_file() or result.is_symlink(), result

comparison = json.loads(Path(".astra/records/comparison.json").read_bytes())
assert sorted(item["entry"] for item in comparison["generated_by"]["inputs"]) == [
    "Model-Fit.χ²#DR-2",
    "data-stages.2MASS.χ²#DR-3",
]
