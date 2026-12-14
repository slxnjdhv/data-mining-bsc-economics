"""List every number in the walkthrough's visible prose that does not appear in the real run output.

Usage: python check_week04_numbers.py <scratch build folder>
Reads full_output.txt and errors.json written by build_week04_walkthrough.py.
"""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

run = Path(sys.argv[1])
page = (Path(__file__).resolve().parents[1] / "week04_eda_nfhs_walkthrough.html").read_text(encoding="utf-8")
ref = (run / "full_output.txt").read_text(encoding="utf-8") + "\n" + " ".join(json.loads((run / "errors.json").read_text(encoding="utf-8")).values())

def norm(s):
    return s.replace(",", "").replace("−", "-").lstrip("+")

ref_nums = set()
for tok in re.findall(r"-?\d[\d,]*\.?\d*", ref):
    t = norm(tok).rstrip(".")
    ref_nums.add(t); ref_nums.add(t.lstrip("-"))

body = page.split("<body>", 1)[1]
for pat in [r"<script>.*?</script>", r"<pre[^>]*>.*?</pre>", r"<textarea[^>]*>.*?</textarea>", r"<table.*?</table>", r"<code>.*?</code>", r'src="data:[^"]*"']:
    body = re.sub(pat, " ", body, flags=re.S)
import html as _h
text = _h.unescape(re.sub(r"<[^>]+>", " ", body))
# numbers that are structure, not results: step numbers, years, ages, ratios, code constants explained in prose
OK = set("0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 20 21 22 25 30 33 40 49 50 55 59 60 65 75 80 100 104 1000 2000 5000 10000 2019 2021 2015 2016 1.5 0.5 3.6 11.0 0.3".split())
bad = {}
for m in re.finditer(r"(?<![\w.])[-−+]?\d[\d,]*(?:\.\d+)?", text):
    t = norm(m.group(0))
    if t in ref_nums or t.lstrip("-") in ref_nums or t in OK:
        continue
    ctx = text[max(0, m.start() - 50): m.end() + 30].replace("\n", " ")
    bad.setdefault(t, ctx)
for k, v in sorted(bad.items()):
    print(f"{k:>10} | ...{v}...")
print(len(bad), "numbers not found in the run output (check each by hand)")
