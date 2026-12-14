"""Week 4: fill the Google Drive links (Tuesday notebooks folder, Wednesday notebook per track). Runs last. Safe to re-run.
Drive folder 'Data Mining (B.Sc. Economics) - Colab lab notebooks / Week 04 - EDA and data preparation' (owner: course Gmail)."""
import os, re, sys
WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WEB, "week04_eda_dashboards.html")
FOLDER = "https://drive.google.com/drive/folders/1Djx9RIuijpjG79i_XJcRJ-jpxg2zKTX6"
LINKS = {"driveTue": FOLDER,
         "driveWedA": "https://drive.google.com/file/d/1UxWRH881Dzzjvc0rdgoY9omBeYhMD4X7/view",
         "driveWedB": "https://drive.google.com/file/d/1gZwE8NQveZK4zf7OaqYbPfTZN932aYWa/view",
         "driveWedC": "https://drive.google.com/file/d/1BNCZXqsbFxZC8JDNy9e33db-5T6jupSp/view",
         "driveWedD": "https://drive.google.com/file/d/17WYzr0e2_Kpiacdc4ndZYaTBBN8Pr2a8/view"}
s = open(P, encoding="utf-8").read()
for i, url in LINKS.items():
    s, n = re.subn(rf'(<a\b[^>]*\bid="{i}"[^>]*\bhref=")[^"]*(")', rf"\g<1>{url}\2", s)
    if n == 0:
        s, n = re.subn(rf'(<a\b[^>]*\bhref=")[^"]*("[^>]*\bid="{i}")', rf"\g<1>{url}\2", s)
    assert n == 1, (i, n)
open(P, "w", encoding="utf-8").write(s)
print("drive links filled:", len(LINKS))
