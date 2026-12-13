"""Serve the page locally, exercise search/heart/filter, screenshot phone + laptop, report console errors."""
import subprocess, sys, time
from playwright.sync_api import sync_playwright

site, out = sys.argv[1], sys.argv[2]
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8765", "-d", site],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
errs = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, vp in [("phone", {"width": 390, "height": 844}), ("laptop", {"width": 1280, "height": 860})]:
            pg = b.new_page(viewport=vp, device_scale_factor=2 if name == "phone" else 1)
            pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto("http://localhost:8765/index.html")
            pg.wait_for_selector(".card")
            pg.wait_for_timeout(1200)
            print(name, "status:", pg.text_content("#shown"))
            pg.screenshot(path=f"{out}/{name}.png")
            if name == "phone":
                pg.click(".card:nth-child(2) .pick")
                pg.click(".card:nth-child(5) .pick")
                print("hearted:", pg.text_content("#nPick"))
                pg.fill("#q", "salmon")
                print("search salmon:", pg.text_content("#shown"))
                pg.fill("#q", "")
                pg.click(".chip >> text=Beef & steak")
                print("chip beef:", pg.text_content("#shown"))
                pg.click(".chip >> text=Beef & steak")
                pg.click("#onlyPicks")
                print("only picks:", pg.text_content("#shown"))
                pg.click("#copy")
                pg.wait_for_timeout(300)
                print("sheet text:", pg.input_value("#shText")[:200].replace("\n", " | "))
                pg.screenshot(path=f"{out}/phone_sheet.png")
                sw = pg.evaluate("document.documentElement.scrollWidth")
                print("phone scrollWidth:", sw)
        b.close()
finally:
    srv.terminate()
print("errors:", errs)
