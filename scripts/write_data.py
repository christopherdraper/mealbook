"""Write the compact recipes.json the page loads: [rid, name, slug, vid, sprite, slot] per recipe."""
import json, sys

rows = json.load(open(sys.argv[1], encoding="utf-8"))
out = []
for r in rows:
    slug = r["url"].split("/recipes/")[1].rsplit("/", 1)[0]
    assert r["url"].endswith(f"/{r['vid']}"), r["url"]
    out.append([r["rid"], r["name"], slug, r["vid"], r["sp"], r["sl"]])
with open(sys.argv[2], "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in out) + "\n]\n")
print(len(out), "recipes written")
