"""Kindle-/EPUB-Ausgabe: Manuskript (Markdown-Export) -> EPUB 3 mit fließendem Text.

Aufruf:  python tools/epub.py
Ergebnis: satz/ESP32-Grundlagen-und-Praxisbeispiele.epub
Unterschiede zum Druck: kein Stichwortverzeichnis (keine Seitenzahlen), Kurzinfo-Kästen
als Text statt Grafik, alle Links anklickbar, Abbildungen als PNG.
"""
import html, re, subprocess, sys, tempfile, time, uuid, zipfile
from datetime import date
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from satz import zerlegen, md2html, BILDER, TITEL, WEB, EDGE, SATZ, KAP_MIT_CODE  # noqa: E402

EPUB = SATZ / "ESP32-Grundlagen-und-Praxisbeispiele.epub"
COVER = ROOT / "vorschau" / "Cover-vorne-Kindle.jpg"
AUTOR = "netfire1502"
BUCH_ID = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, 'esp32-buch/' + TITEL)}"

CSS = """
body { font-family: serif; line-height: 1.45; margin: 0 2%; }
h1, h2, h3, h4 { font-family: sans-serif; line-height: 1.2; page-break-after: avoid; }
h1 { font-size: 1.7em; color: #1f6f43; margin: 1.5em 0 .8em; }
h2 { font-size: 1.45em; color: #1f6f43; margin: 1em 0 .6em; }
h3 { font-size: 1.15em; color: #1f6f43; margin: 1.3em 0 .4em; }
h4 { font-size: 1em; margin: 1em 0 .3em; }
.marke { font-family: sans-serif; font-size: .8em; letter-spacing: .15em; text-transform: uppercase;
  color: #1f6f43; margin: 0; }
p { margin: 0 0 .6em; text-indent: 0; }
code { font-family: monospace; font-size: .88em; }
pre { font-family: monospace; font-size: .72em; line-height: 1.3; white-space: pre-wrap; word-wrap: break-word;
  background: #f4f4f1; border-left: 3px solid #1f6f43; padding: .5em .6em; margin: .4em 0 1em; }
pre code { font-size: 1em; }
table { border-collapse: collapse; width: 100%; font-size: .85em; margin: .5em 0 1em; }
th { background: #1f6f43; color: #fff; text-align: left; padding: .3em .4em; }
td { border-bottom: 1px solid #ccc; padding: .3em .4em; vertical-align: top; }
blockquote { margin: .6em 0 1em; padding: .5em .8em; background: #eef5f0; border-left: 3px solid #1f6f43; }
.hinweis { padding: .5em .8em; }
.achtung { background: #fdf0e6; border-left: 3px solid #d9711c; }
.tipp { background: #eef5f0; border-left: 3px solid #1f6f43; }
.warnung { border: 3px solid #c62828; padding: .8em; background: #fff7f6; }
.warnung h1 { color: #c62828; margin-top: 0; }
figure, div.bild { margin: .8em 0 1.2em; text-align: center; page-break-inside: avoid; }
img { max-width: 100%; }
figcaption, p.bu { font-family: sans-serif; font-size: .8em; color: #666; text-align: center; }
.weblink { font-family: sans-serif; font-size: .9em; border-top: 1px dotted #999; padding-top: .4em; margin-top: 1em; }
.titel { text-align: center; margin-top: 25%; }
.titel h1 { font-size: 2.1em; color: #1a1a1a; }
.titel .autor { font-family: sans-serif; font-size: 1.2em; font-weight: bold; margin-top: 2em; }
.impressum p { font-size: .85em; }
.danke { text-align: center; }
a { color: #1f6f43; }
"""


def xhtml(titel, body, klasse=""):
    cls = f' class="{klasse}"' if klasse else ""
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
            f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" '
            f'xml:lang="de" lang="de"><head><meta charset="utf-8"/><title>{html.escape(titel)}</title>'
            f'<link rel="stylesheet" type="text/css" href="../css/buch.css"/></head>'
            f'<body{cls}>{body}</body></html>')


# ---------- Abbildungen ----------

def svg_zu_png(svg, png, breite=1400):
    """Rendert eine SVG-Datei über headless Edge in ein PNG mit passender Höhe."""
    kopf = svg.read_text(encoding="utf-8")[:2000]
    vb = re.search(r'viewBox="([\d.\s-]+)"', kopf)
    w, h = [float(x) for x in vb.group(1).split()][2:]
    hoehe = int(breite * h / w) + 2
    seite = png.with_suffix(".html")
    seite.write_text(f'<html><body style="margin:0;background:#fff"><img src="{svg.as_uri()}" '
                     f'style="width:{breite}px;display:block"></body></html>', encoding="utf-8")
    png.unlink(missing_ok=True)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={tempfile.mkdtemp()}",
                    "--hide-scrollbars", f"--screenshot={png}", f"--window-size={breite},{hoehe}",
                    seite.as_uri()], capture_output=True, timeout=90)
    for _ in range(30):
        if png.exists() and png.stat().st_size:
            break
        time.sleep(1)
    time.sleep(1)
    seite.unlink()
    Image.open(png).convert("RGB").save(png, optimize=True)


def bilder_epub(text, bildliste):
    def ersetzen(m):
        alt = m.group(1).strip()
        for teil, datei in BILDER:
            if teil in alt:
                name = Path(datei).parent.name + "-" + Path(datei).stem + ".png"
                bildliste[name] = ROOT / datei
                return (f'\n<div class="bild"><img src="../images/{name}" alt="{html.escape(alt)}"/>'
                        f'<p class="bu">{html.escape(alt)}</p></div>\n')
        raise SystemExit(f"Kein Bild für: {alt}")
    return re.sub(r"^&#91;image:\s*(.*?)\\?\]\s*$", ersetzen, text, flags=re.M)


# ---------- Links ----------

URL = re.compile(r"(?<![\w/.])((?:https?://)?(?:netfire1502\.github\.io/esp32-buch|github\.com/netfire1502/esp32-buch)"
                 r"[\w./#-]*[\w/])")


def verlinken(h):
    """Macht Buch-URLs im Fließtext anklickbar (nicht in Code-Blöcken oder bestehenden Links)."""
    teile, out, sperre = re.split(r"(<[^>]+>)", h), [], 0
    for t in teile:
        if t.startswith("<"):
            if re.match(r"<(pre|a)[\s>]", t):
                sperre += 1
            elif re.match(r"</(pre|a)>", t):
                sperre -= 1
            out.append(t)
        elif sperre:
            out.append(t)
        else:
            out.append(URL.sub(lambda m: f'<a href="{m.group(1) if m.group(1).startswith("http") else "https://" + m.group(1)}">'
                                         f'{m.group(1)}</a>', t))
    return "".join(out)


def link(pfad):
    return f'<a href="https://{WEB}/{pfad}">{WEB}/{pfad}</a>'


# ---------- Aufbau ----------

def bauen():
    md = (SATZ / "manuskript.md").read_text(encoding="utf-8")
    # Im eBook gibt es keine feste Größe: Hinweise auf den Maßstab 1:1 anpassen
    md = md.replace("im Maßstab 1:1\\]", "(im gedruckten Buch im Maßstab 1:1)\\]")
    md = md.replace("in Originalgröße. Leg dein Board einfach auf die Seite, dann siehst du sofort, welches du vor dir hast.",
                    "im Größenvergleich. Im gedruckten Buch sind sie in Originalgröße abgebildet.")
    # Das eBook hat keine eigene ISBN: Platzhalterzeile entfernen; eine echte ISBN gilt nur fürs Taschenbuch
    md = re.sub(r"^\*\*ISBN:\*\* \\\[ISBN eintragen\\\]\s*$\n?", "", md, flags=re.M)
    md = re.sub(r"^\*\*ISBN:\*\* (?=\d)", "**ISBN der Taschenbuchausgabe:** ", md, flags=re.M)
    bildliste, kapitel = {}, []  # kapitel: (datei, titel, xhtml, ebene)

    for idx, t in enumerate(zerlegen(md)):
        titel, text = t["titel"], "\n".join(t["zeilen"])
        if t["ebene"] == 1 and idx == 0:
            continue
        inhalt = verlinken(md2html(bilder_epub(text, bildliste)))
        datei = f"t{len(kapitel) + 1:02d}.xhtml"
        if titel.startswith("Sicherheitshinweis"):
            name = titel.split(":", 1)[-1].strip()
            body = f'<section class="warnung" epub:type="preface"><h1>Achtung! {html.escape(name)}</h1>{inhalt}</section>'
            kapitel.append((datei, "Sicherheitshinweis", body, 1))
            continue
        if titel == "Impressum":
            kapitel.append((datei, "Impressum", f'<section class="impressum" epub:type="copyright-page">'
                                               f'<h1>Impressum</h1>{inhalt}</section>', 1))
            continue
        if titel.startswith("Hat dir das Buch gefallen"):
            kapitel.append((datei, titel, f'<section class="danke"><p>★★★★★</p><h1>{html.escape(titel)}</h1>'
                                          f'{inhalt}</section>', 1))
            continue
        if t["ebene"] == 1:
            nr, _, name = titel.partition(" – ")
            if name:
                body = f'<section epub:type="part"><p class="marke">{html.escape(nr)}</p><h1>{html.escape(name)}</h1>{inhalt}</section>'
            else:
                body = f'<section><h1>{html.escape(titel)}</h1>{inhalt}</section>'
            kapitel.append((datei, titel, body, 1))
            continue
        m = re.match(r"^(Kapitel|Projekt) (\d+) – (.+)$", titel)
        if m and m.group(1) == "Projekt":
            nr = int(m.group(2))
            inhalt += f'<p class="weblink">Code zum Kopieren und Herunterladen: {link(f"p{nr}")}</p>'
            marke = f"Projekt {nr}"
        elif m:
            nr = int(m.group(2))
            marke = f"Kapitel {nr}"
            if nr in KAP_MIT_CODE:
                hinweis = f'<p class="hinweis tipp"><strong>Code zu diesem Kapitel:</strong> {link(f"k{nr}")}</p>'
                inhalt = inhalt.replace("</p>", "</p>" + hinweis, 1)
        else:
            marke = ""
        name = m.group(3) if m else titel
        kopf = f'<p class="marke">{html.escape(marke)}</p>' if marke else ""
        kapitel.append((datei, titel, f'<section epub:type="chapter">{kopf}<h2>{html.escape(name)}</h2>{inhalt}</section>', 2))

    return kapitel, bildliste


def packen(kapitel, bildliste):
    bilddir = SATZ / "epub-bilder"
    bilddir.mkdir(exist_ok=True)
    for name, svg in bildliste.items():
        png = bilddir / name
        if not png.exists() or png.stat().st_mtime < svg.stat().st_mtime:
            svg_zu_png(svg, png)
            print("Bild", name, Image.open(png).size)

    titelseite = (f'<section class="titel" epub:type="titlepage"><h1>{html.escape(TITEL)}</h1>'
                  f'<p>Vom ersten Blinken bis zum eigenen Smart-Home-Gerät – mit 9 Praxisprojekten</p>'
                  f'<p class="autor">{AUTOR}</p></section>')
    cover = '<div style="text-align:center"><img src="../images/cover.jpg" alt="Cover"/></div>'
    dateien = [("cover.xhtml", "Cover", cover, 0), ("titel.xhtml", "Titelseite", titelseite, 0)] + kapitel

    # Inhaltsverzeichnis (nav) mit Teil-Ebene
    toc, offen = [], False
    for datei, titel, _, ebene in kapitel:
        if ebene == 1 and titel.startswith("Teil"):
            if offen:
                toc.append("</ol></li>")
            toc.append(f'<li><a href="text/{datei}">{html.escape(titel)}</a><ol>')
            offen = True
        elif ebene == 1:
            if offen:
                toc.append("</ol></li>")
                offen = False
            toc.append(f'<li><a href="text/{datei}">{html.escape(titel)}</a></li>')
        else:
            toc.append(f'<li><a href="text/{datei}">{html.escape(titel)}</a></li>')
    if offen:
        toc.append("</ol></li>")
    erstes = next(d for d, t, _, e in kapitel if t.startswith("Vorwort") or t.startswith("Teil")) if kapitel else ""
    nav = (f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" '
           f'xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="de" lang="de"><head><meta charset="utf-8"/>'
           f'<title>Inhalt</title><link rel="stylesheet" type="text/css" href="css/buch.css"/></head><body>'
           f'<nav epub:type="toc" id="toc"><h1>Inhalt</h1><ol>{"".join(toc)}</ol></nav>'
           f'<nav epub:type="landmarks" hidden="hidden"><ol>'
           f'<li><a epub:type="cover" href="text/cover.xhtml">Cover</a></li>'
           f'<li><a epub:type="toc" href="nav.xhtml">Inhalt</a></li>'
           f'<li><a epub:type="bodymatter" href="text/{erstes}">Beginn</a></li></ol></nav></body></html>')

    # NCX für ältere Lesegeräte
    punkte = "".join(f'<navPoint id="n{i}" playOrder="{i}"><navLabel><text>{html.escape(t)}</text></navLabel>'
                     f'<content src="text/{d}"/></navPoint>' for i, (d, t, _, _) in enumerate(kapitel, 1))
    ncx = (f'<?xml version="1.0" encoding="utf-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
           f'<head><meta name="dtb:uid" content="{BUCH_ID}"/></head><docTitle><text>{html.escape(TITEL)}</text></docTitle>'
           f'<navMap>{punkte}</navMap></ncx>')

    manifest = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
                '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
                '<item id="css" href="css/buch.css" media-type="text/css"/>',
                '<item id="cover-img" href="images/cover.jpg" media-type="image/jpeg" properties="cover-image"/>']
    spine = []
    for i, (datei, *_rest) in enumerate(dateien):
        manifest.append(f'<item id="x{i}" href="text/{datei}" media-type="application/xhtml+xml"/>')
        spine.append(f'<itemref idref="x{i}"/>' if datei != "cover.xhtml" else f'<itemref idref="x{i}" linear="yes"/>')
        if datei == "titel.xhtml":
            spine.append('<itemref idref="nav"/>')
    for name in bildliste:
        manifest.append(f'<item id="img-{Path(name).stem}" href="images/{name}" media-type="image/png"/>')
    heute = date.today().isoformat()
    opf = (f'<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" '
           f'unique-identifier="bookid" xml:lang="de"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
           f'<dc:identifier id="bookid">{BUCH_ID}</dc:identifier><dc:title>{html.escape(TITEL)}</dc:title>'
           f'<dc:creator>{AUTOR}</dc:creator><dc:language>de</dc:language><dc:date>{heute}</dc:date>'
           f'<meta property="dcterms:modified">{heute}T00:00:00Z</meta><meta name="cover" content="cover-img"/>'
           f'</metadata><manifest>{"".join(manifest)}</manifest><spine toc="ncx">{"".join(spine)}</spine>'
           f'<guide><reference type="cover" title="Cover" href="text/cover.xhtml"/>'
           f'<reference type="toc" title="Inhalt" href="nav.xhtml"/>'
           f'<reference type="text" title="Beginn" href="text/{erstes}"/></guide></package>')

    container = ('<?xml version="1.0" encoding="utf-8"?><container version="1.0" '
                 'xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
                 '<rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>'
                 '</rootfiles></container>')

    texte = {f"OEBPS/text/{d}": xhtml(t, b) for d, t, b, _ in dateien}
    texte.update({"OEBPS/nav.xhtml": nav, "OEBPS/toc.ncx": ncx, "OEBPS/content.opf": opf,
                  "META-INF/container.xml": container})
    for name, inhalt in texte.items():  # Wohlgeformtheit prüfen
        try:
            ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", inhalt).encode("utf-8"))
        except ET.ParseError as e:
            raise SystemExit(f"XML-Fehler in {name}: {e}")

    EPUB.unlink(missing_ok=True)
    with zipfile.ZipFile(EPUB, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        for name, inhalt in texte.items():
            z.writestr(name, inhalt, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/css/buch.css", CSS, compress_type=zipfile.ZIP_DEFLATED)
        z.write(COVER, "OEBPS/images/cover.jpg", compress_type=zipfile.ZIP_DEFLATED)
        for name in bildliste:
            z.write(bilddir / name, f"OEBPS/images/{name}", compress_type=zipfile.ZIP_DEFLATED)
    print(f"{EPUB.name}: {len(kapitel)} Abschnitte, {len(bildliste)} Abbildungen, "
          f"{EPUB.stat().st_size // 1024} KB")


if __name__ == "__main__":
    packen(*bauen())
