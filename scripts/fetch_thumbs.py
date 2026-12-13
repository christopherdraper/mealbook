"""Download every recipe thumbnail (parallel, polite) into a dedicated directory."""
import json, os, sys, subprocess
from concurrent.futures import ThreadPoolExecutor

rows = json.load(open(sys.argv[1], encoding="utf-8"))
outdir = sys.argv[2]
os.makedirs(outdir, exist_ok=True)


def get(r):
    dest = os.path.join(outdir, f"{r['rid']}.img")
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return r["rid"], "200"
    code = subprocess.run(
        ["curl", "-s", "-o", dest, "-w", "%{http_code}", "--max-time", "30", r["img"]],
        capture_output=True, text=True,
    ).stdout
    return r["rid"], code


with ThreadPoolExecutor(max_workers=8) as ex:
    results = list(ex.map(get, rows))
bad = [(rid, c) for rid, c in results if c != "200"]
print("downloaded:", len(results) - len(bad), "failed:", len(bad), bad[:10])
