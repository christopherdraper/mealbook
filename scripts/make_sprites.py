"""Pack recipe thumbnails into 10x10 WebP sprite sheets and record each recipe's sprite slot."""
import json, os, sys
from PIL import Image, ImageOps

rows_path, thumbs_dir, out_dir = sys.argv[1:4]
TILE, GRID = 160, 10
PER = GRID * GRID
rows = json.load(open(rows_path, encoding="utf-8"))
os.makedirs(out_dir, exist_ok=True)

failed = []
for s in range(0, len(rows), PER):
    chunk = rows[s:s + PER]
    sheet = Image.new("RGB", (TILE * GRID, TILE * GRID), (238, 236, 232))
    for i, r in enumerate(chunk):
        try:
            im = Image.open(os.path.join(thumbs_dir, f"{r['rid']}.img"))
            im = ImageOps.exif_transpose(im).convert("RGB")
            im = ImageOps.fit(im, (TILE, TILE), Image.LANCZOS)
            sheet.paste(im, ((i % GRID) * TILE, (i // GRID) * TILE))
        except Exception as e:  # keep the grey tile, note it
            failed.append((r["rid"], str(e)[:60]))
        r["sp"] = s // PER
        r["sl"] = i
    sheet.save(os.path.join(out_dir, f"s{s // PER}.webp"), "WEBP", quality=62, method=6)

json.dump(rows, open(rows_path, "w", encoding="utf-8"), ensure_ascii=False)
print("sprites:", -(-len(rows) // PER), "failed images:", failed)
