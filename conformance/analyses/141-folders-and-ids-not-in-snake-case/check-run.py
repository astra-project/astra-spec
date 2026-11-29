"""The relative URL in the specification leads to the producer's result."""

import json
from pathlib import Path

artifact = Path("data-stages/2MASS/results/DR-2/chi2.txt")
assert artifact.is_file() or artifact.is_symlink(), artifact
record = Path("data-stages/2MASS/.astra/records/DR-2/chi2.json")
assert json.loads(record.read_bytes())["address"] == "chi2#DR-2"
