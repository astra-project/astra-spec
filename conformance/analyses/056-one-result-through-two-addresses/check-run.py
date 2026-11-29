"""Run in the case's working folder after a runner has built its results."""

import hashlib
import json
from pathlib import Path

expected = {
    ".astra/records/comparison.json": ("comparison", b"sample a\nsample a\nsample b\n"),
    "stage/inner/.astra/records/base.json": ("base", b"sample\n"),
    "stage/inner/.astra/records/u1/output1.json": ("output1#u1", b"sample a\n"),
    "stage/inner/.astra/records/u2/output1.json": ("output1#u2", b"sample b\n"),
}
records = {p.as_posix() for p in Path(".").glob("**/.astra/records/**/*.json")}
assert records == expected.keys(), records
assert not list(Path("results").glob("*/*.txt")), "a nested result was copied to the root"
for path, (address, content) in expected.items():
    record = json.loads(Path(path).read_text())
    assert record["address"] == address, path
    assert record["content_hash"] == "sha256:" + hashlib.sha256(content).hexdigest(), path
    assert record["size"] == len(content), path
    result = Path(path.replace(".astra/records/", "results/")).with_suffix(".txt")
    assert result.is_file() or result.is_symlink(), result

comparison = json.loads(Path(".astra/records/comparison.json").read_text())
entries = sorted(item["entry"] for item in comparison["generated_by"]["inputs"])
assert entries == ["inner.output1#u1", "inner.output1#u2", "stage.inner.output1#u1"], entries
