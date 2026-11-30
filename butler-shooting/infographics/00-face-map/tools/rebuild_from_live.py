"""Rebuild index.html from template.html and the data block of an existing build, without re-running prep.py
(prep.py re-encodes face.webp, and the coordinator asked that it not be rerun).
python3 tools/rebuild_from_live.py SOURCE_INDEX OUT_INDEX [JSON_OVERRIDES]
JSON_OVERRIDES, if given, is a JSON object merged into D.shares and D.quote, e.g. the three-outcome shares from RESULTS.md."""
import json, re, sys
from pathlib import Path
here = Path(__file__).resolve().parent.parent
src = Path(sys.argv[1]).read_text(encoding="utf-8")
m = re.search(r"^const D = (\{.*\});$", src, re.M)
D = json.loads(m.group(1))
if len(sys.argv) > 3:
    o = json.loads(sys.argv[3])
    D["shares"] = o.get("shares", D["shares"]); D["quote"].update(o.get("quote", {}))
out = (here / "template.html").read_text(encoding="utf-8").replace("__DATA__", json.dumps(D))
Path(sys.argv[2]).write_text(out, encoding="utf-8")
print("shares", D["shares"])
