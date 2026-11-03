"""out_<ats>.json (third keyer) -> a key module audit_keys.py can score."""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])
import rules_keyer as rk
rows = {(r["benchmark_id"], r["question"]): r["row"] for r in json.loads(Path(sys.argv[1]).read_text())["rows"]}
Path(sys.argv[2]).write_text(rk.render_module(rows, "Third key (audit), rules v4 + v4a-v4e"))
print(len(rows), "rows")
