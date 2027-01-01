#!/usr/bin/env python3
"""Submeniul „Cu ce vin oamenii” — o singură listă pentru tot site-ul.

Pagină nouă: adaugi un rând în SITUATII, rulezi `py -X utf8 gen-meniu.py`,
apoi gen-articole.py și gen-episoade.py, apoi din nou gen-meniu.py. Scriptul actualizează toate paginile
și șabloanele din generatoare. În listă intră doar pagini deja publicate.
"""
import glob, re

ETICHETA = "Cu ce vin oamenii"
SITUATII = [
    ("/depresie", "Depresie"),
    ("/anxietate", "Anxietate"),
    ("/atacuri-de-panica", "Atacuri de panică"),
    ("/blog/burnout-la-locul-de-munca", "Burnout"),
    ("/#cu-ce-vin", "Toate situațiile"),
]

def bloc(cale, mobil):
    ind = "  " if mobil else "    "
    click = ' onclick="closeMenu()"' if mobil else ""
    act = lambda u: ' class="active"' if u == cale else ""
    pe = any(u == cale for u, _ in SITUATII)
    li = "\n".join(f'{ind}    <a href="{u}"{act(u)}{click}>{t}</a>' for u, t in SITUATII)
    if mobil:
        return (f'{ind}<!-- MENIU-SITUATII-M -->\n{ind}<details class="mob-drop"{" open" if pe else ""}>\n'
                f'{ind}  <summary>{ETICHETA}</summary>\n{li}\n{ind}</details>\n{ind}<!-- /MENIU-SITUATII-M -->\n')
    return (f'{ind}<!-- MENIU-SITUATII -->\n{ind}<div class="nav-drop">\n'
            f'{ind}  <button type="button" class="nav-drop-btn{" active" if pe else ""}">{ETICHETA}</button>\n'
            f'{ind}  <div class="nav-drop-list">\n{li}\n{ind}  </div>\n{ind}</div>\n{ind}<!-- /MENIU-SITUATII -->\n')

n = 0
for f in sorted(glob.glob("*.html") + glob.glob("blog/*.html") + glob.glob("nc/*.html")
                + ["gen-articole.py", "gen-episoade.py"]):
    s = open(f, encoding="utf-8", newline="").read()
    if 'class="nav-links"' not in s:
        continue
    cale = "/" + f.replace("\\", "/")[:-5] if f.endswith(".html") else ""
    s = re.sub(r"[ \t]*<!-- MENIU-SITUATII((?:-M)?) -->.*?<!-- /MENIU-SITUATII\1 -->\r?\n", "", s, flags=re.S) \
        if "MENIU-SITUATII" in s else s
    s, a = re.subn(r'([ \t]*<a href="/terapie-cuplu"(?: class="active")?>Terapie de cuplu</a>\r?\n)',
                   lambda m: m[1] + bloc(cale, False), s, count=1)
    s, b = re.subn(r'([ \t]*<a href="/terapie-cuplu"(?: class="active")? onclick="closeMenu\(\)">Terapie de cuplu</a>\r?\n)',
                   lambda m: m[1] + bloc(cale, True), s, count=1)
    if (a, b) != (1, 1):
        print(f"  ATENTIE {f}: desktop={a}, mobil={b}")
    open(f, "w", encoding="utf-8", newline="").write(s)
    n += 1
print(f"OK — submeniul e în {n} fișiere")
