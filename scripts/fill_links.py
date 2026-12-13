"""Derive links for recipes missing from the listing, check each one live, keep only those that load."""
import json, re, sys, time, unicodedata, subprocess

path = sys.argv[1]
rows = json.load(open(path, encoding="utf-8"))
STOP = {"with", "and", "of", "a"}


def slugify(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = s.lower().replace("&", " ")
    words = re.findall(r"[a-z0-9]+", s.replace("'", "").replace("’", ""))
    return "-".join(w for w in words if w not in STOP)


known = [r for r in rows if r["url"]]
ok = sum(slugify(r["name"]) == r["url"].split("/recipes/")[1].rsplit("/", 1)[0] for r in known)
print(f"rule matches {ok}/{len(known)} known links")

live = dead = 0
for r in rows:
    if r["url"]:
        r["unlisted"] = False
        continue
    r["unlisted"] = True
    url = f"https://www.mealime.com/recipes/{slugify(r['name'])}/{r['vid']}"
    code = subprocess.run(
        ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "20", url],
        capture_output=True, text=True,
    ).stdout
    if code == "200":
        r["url"] = url
        live += 1
    else:
        dead += 1
    time.sleep(0.3)
print("unlisted recipes: link works", live, "| no working page", dead)
json.dump(rows, open(path, "w", encoding="utf-8"), ensure_ascii=False)
