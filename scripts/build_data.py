"""Join Mealime's embedded catalog with the real recipe links from the listing pages.

One row per recipe (recipeId). The display variant is the one Mealime's own
listing pages link to; if a recipe never appears in the listing, fall back to
its lowest-id variant whose group is Default/Classic.
"""
import json, re, sys
from collections import defaultdict, Counter

catalog_html, links_txt, out_json = sys.argv[1:4]

html = open(catalog_html, encoding="utf-8").read()
m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html, re.S)
variants = json.loads(m.group(1))["props"]["pageProps"]["reducedVariants"]
by_vid = {v["id"]: v for v in variants}

links = []
pages = Counter()
for line in open(links_txt, encoding="utf-8"):
    page, href = line.rstrip("\n").split("\t")
    pages[int(page)] += 1
    vid = int(href.rsplit("/", 1)[1])
    links.append((int(page), href, vid))

print("pages with links:", len(pages), "min/max page:", min(pages), max(pages))
print("pages not 24:", {p: c for p, c in pages.items() if c != 24})
missing_pages = sorted(set(range(1, 69)) - set(pages))
print("pages with no links:", missing_pages)

seen_vid = {}
for page, href, vid in links:
    seen_vid.setdefault(vid, (page, href))
print("unique linked variants:", len(seen_vid))
not_in_catalog = [vid for vid in seen_vid if vid not in by_vid]
print("linked variants missing from catalog:", len(not_in_catalog), not_in_catalog[:5])

groups = defaultdict(list)
for v in variants:
    groups[v["recipeId"]].append(v)

rows = []
linked_recipes = 0
for rid, vs in groups.items():
    vs.sort(key=lambda x: x["id"])
    linked = [v for v in vs if v["id"] in seen_vid]
    if linked:
        main = linked[0]
        page, href = seen_vid[main["id"]]
        linked_recipes += 1
    else:
        pref = [v for v in vs if v["group_label"] in ("Default", "Classic")]
        main = (pref or vs)[0]
        page, href = None, None
    alt_names = sorted({v["name"] for v in vs if v["name"] != main["name"]})
    rows.append({
        "rid": rid,
        "vid": main["id"],
        "name": main["name"],
        "img": main["img"],
        "url": ("https://www.mealime.com" + href) if href else None,
        "page": page,
        "alt": alt_names,
    })

# Site order: listing page order (newest first); unlisted recipes after, newest id first.
order = {vid: i for i, (_, _, vid) in enumerate(links)}
rows.sort(key=lambda r: (order.get(r["vid"], 10**9), -r["vid"]))

print("recipes:", len(rows), "with real link:", linked_recipes, "without:", len(rows) - linked_recipes)
print("dup names among rows:", sum(c - 1 for c in Counter(r["name"] for r in rows).values() if c > 1))
json.dump(rows, open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
for r in rows[:3] + rows[-3:]:
    print(r["name"], "|", r["url"])
