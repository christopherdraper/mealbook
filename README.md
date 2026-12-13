# Mealime Favorites Finder

A photo grid of every recipe from Mealime's public catalog: 1,676 recipes captured on December 5, 2026, after Mealime shut down. You can search, filter by protein or dish type, heart the recipes you recognize, and copy your list.

Each card links to the recipe's page on mealime.com. Those links stop working when the site goes down. The photos are stored in this repo, so the grid keeps working without mealime.com.

## Run it

The page loads `recipes.json` with `fetch()`, so it needs to be served over HTTP. Opening `index.html` straight from disk won't work.

```sh
python3 -m http.server 8000
# then open http://localhost:8000
```

Hearts are kept in your browser's `localStorage`. They stay on that one browser and are not saved to the repo.

## Files

| Path | What it is |
| --- | --- |
| `index.html` | The whole page: markup, styles and script |
| `recipes.json` | One row per recipe: `[recipeId, name, slug, variantId, sprite, slot]` |
| `img/s0.webp` … `img/s16.webp` | Recipe photos packed 100 to a sheet (10×10 grid of 160 px tiles) |
| `scripts/` | The pipeline that built the data (see below) |

## How the data was built

mealime.com/recipes embeds the full catalog (3,291 diet variants of 1,676 recipes) in its `__NEXT_DATA__` JSON. The listing pages link to one variant per recipe. Run the pipeline from the repo root. It only works while mealime.com is still up.

```sh
mkdir -p raw && curl -s -o raw/p1.html "https://www.mealime.com/recipes?page=1"
bash scripts/fetch_listing.sh raw/listing                        # real recipe links from all listing pages
python3 scripts/build_data.py raw/p1.html raw/listing/links.txt work.json   # one row per recipe
python3 scripts/fill_links.py work.json                          # derive and test links for the 68 unlisted recipes
python3 scripts/fetch_thumbs.py work.json raw/thumbs             # download photos
python3 scripts/make_sprites.py work.json raw/thumbs img         # pack photos into sprite sheets
python3 scripts/write_data.py work.json recipes.json             # write the file the page loads
python3 scripts/shot.py . shots                                  # optional: Playwright smoke test and screenshots
```

## Ownership

The recipe names, photos and linked recipe content belong to Mealime / Albertsons Companies. Keep this repo private and for personal use.
