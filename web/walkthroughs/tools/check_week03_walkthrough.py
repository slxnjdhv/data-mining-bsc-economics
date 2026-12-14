# Checks for web/walkthroughs/week03_clean_survey_walkthrough.html
#   python web/walkthroughs/tools/check_week03_walkthrough.py  [path to run_stdout.txt]
# Needs esprima (system Python). Checks:
#   1. the inline script parses (esprima.parseScript)
#   2. page rules: doctype, title, claude:search meta right after the title, viewport, no alert/confirm/prompt/print
#   3. every data-* hook used by the script has its data
#   4. number audit: every number in the visible prose must appear in the real run output or the embedded data
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

import esprima

PAGE = Path(__file__).resolve().parents[1] / "week03_clean_survey_walkthrough.html"
html = PAGE.read_text(encoding="utf-8")

# 1. JS parses
scripts = re.findall(r"<script>(.*?)</script>", html, flags=re.S)
assert len(scripts) == 1
js = scripts[0]
esprima.parseScript(js)
print("JS parses with esprima:", len(js), "chars")

# 2. page rules
assert html.startswith("<!DOCTYPE html>")
m = re.search(r"<title>Survey cleaning walkthrough</title>\s*<meta name=\"claude:search\" content=\"([^\"]+)\">", html)
assert m, "title + claude:search"
assert len(m.group(1)) < 600, len(m.group(1))
assert 'name="viewport" content="width=device-width' in html
for bad in ["alert(", "confirm(", "prompt(", "window.print", "download="]:
    assert bad not in js and bad not in html.replace(js, ""), bad
ext = re.findall(r'(?:src|href)="(https?://[^"]+)"', html)
assert all("fonts.googleapis.com" in u or "fonts.gstatic.com" in u for u in ext), ext
assert html.rstrip().endswith("</html>") and html.find("<script>") > html.find("</main>")
print("claude:search length:", len(m.group(1)), "| external URLs:", sorted(set(ext)))

# 3. data hooks
D = json.loads(re.search(r"/\*D>\*/(.*?)/\*<D\*/", js, flags=re.S).group(1).replace("<\\/", "</"))
for k in re.findall(r'data-code="(\d+)"', html):
    assert k in D["code"], k
for k in re.findall(r'data-out="(\d+)"', html):
    assert k in D["out"], k
for k in re.findall(r'data-err="(\d+)"', html):
    assert k in D["err"] and not D["err"][k]["ok"], k
for k in re.findall(r'data-for="(\d+)"', html):
    n = len(D["code"][k])
    covered = set()
    for rng in re.findall(r'data-for="' + k + r'".*?</ol>', html, flags=re.S)[0:1]:
        for spec in re.findall(r'data-l="([^"]+)"', rng):
            for part in spec.split(","):
                a, _, b = part.partition("-")
                covered.update(range(int(a), int(b or a) + 1))
    missing = sorted(set(range(1, n + 1)) - covered)
    assert not missing, (k, missing)
    assert max(covered) <= n, (k, max(covered), n)
print("Line-by-line notes cover every code line of all", len(D["code"]), "steps")
for img in ["outliers_box", "imputation_compare", "before_after_hist"]:
    assert re.search(r'data-img="' + img + r'" src="data:image/png;base64,', html), img
print("Images embedded")

# 4. number audit of visible prose (outside the script)
class T(HTMLParser):
    def __init__(self):
        super().__init__(); self.skip = 0; self.out = []
    def handle_starttag(self, tag, a):
        if tag in ("script", "style"): self.skip += 1
    def handle_endtag(self, tag):
        if tag in ("script", "style"): self.skip -= 1
    def handle_data(self, d):
        if not self.skip: self.out.append(d)
t = T(); t.feed(html.replace(js, ""))
text = " ".join(t.out)
run = Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) > 1 else ""
pool = run + json.dumps(D) + "\n".join("\n".join(v) for v in D["code"].values())
pool_nums = set(n.replace(",", "") for n in re.findall(r"-?\d[\d,]*\.?\d*", pool))
nums = re.findall(r"-?\d[\d,]*\.?\d*", text)
unknown = sorted({n for n in nums if n.replace(",", "").rstrip(".") not in pool_nums})
print("Numbers in prose:", len(nums), "| not found verbatim in run output or data:", unknown)
