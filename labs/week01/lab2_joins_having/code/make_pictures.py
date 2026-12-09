"""Still pictures for the Wednesday manual and report: the last frame of each animated picture on the website.

Opens web/week01_databases_sql.html in headless Edge (Playwright), jumps every animation to its end,
and saves each picture as img/pic_<id>.png (2x resolution). Run after web/content/patch_easy_wed_week01.py:
    python labs/week01/lab2_joins_having/code/make_pictures.py"""
from pathlib import Path
from playwright.sync_api import sync_playwright

LAB = Path(__file__).resolve().parent.parent
PAGE = LAB.parents[2] / "web" / "week01_databases_sql.html"
IDS = ["w1a", "w1b", "w1c", "w2a", "w2b", "w2c", "w2d", "wdf"]
END = """.easy .anim *{animation-delay:0s!important;animation-duration:1ms!important;animation-play-state:running!important}
.eplay{display:none!important}"""

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    page = browser.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
    page.goto(PAGE.as_uri())
    page.evaluate("""() => { const t=[...document.querySelectorAll('button,a')].find(b=>/^\\s*Wed/.test(b.textContent)); if (t) t.click(); }""")
    page.evaluate("() => document.querySelectorAll('details.wedpics').forEach(d => d.open = true)")
    page.add_style_tag(content=END)
    page.wait_for_timeout(800)
    for bid in IDS:
        svg = page.locator(f"#pic-{bid} figure svg")
        svg.scroll_into_view_if_needed()
        page.wait_for_timeout(150)
        out = LAB / "img" / f"pic_{bid}.png"
        svg.screenshot(path=str(out), omit_background=False)
        print("wrote", out.name)
    browser.close()
