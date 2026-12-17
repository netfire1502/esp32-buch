"""Buchsatz: Manuskript (Markdown-Export) -> gestaltetes PDF im KDP-Format 6,69 x 9,61 Zoll (16,99 x 24,41 cm).

Aufruf:  python tools/satz.py [satz/manuskript.md]
Ergebnis: satz/buch.html und satz/ESP32-Grundlagen-und-Praxisbeispiele.pdf
Zwei Durchgänge: der erste ermittelt die Seitenzahlen für das Inhaltsverzeichnis.
"""
import html, re, subprocess, sys
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from projekte import PROJEKTE  # noqa: E402
from grundlagen import KAPITEL  # noqa: E402
import register  # noqa: E402
KAP_MIT_CODE = {k['nr'] for k in KAPITEL}

TITEL = "ESP32 Grundlagen und Praxisbeispiele"
WEB = "netfire1502.github.io/esp32-buch"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SATZ = ROOT / "satz"
PDF = SATZ / "ESP32-Grundlagen-und-Praxisbeispiele.pdf"
PRJ = {p["nr"]: p for p in PROJEKTE}

# Bildunterschrift (Teiltext) -> Grafikdatei relativ zum Repo
BILDER = [
    ("Verdrahtung der Wetterstation", "schaltplan/projekt-1.svg"),
    ("Verdrahtung des E-Paper", "schaltplan/projekt-6.svg"),
    ("Verdrahtung des Stromzähler", "schaltplan/projekt-7.svg"),
    ("Maßstab 1:1", "boards/uebersicht.svg"),
    ("DevKit V1: was schon", "boards/devkit.svg"),
    ("Cheap Yellow Display (ESP32-2432S028R)", "boards/cyd.svg"),
    ("T-Display S3 mit den beiden Tasten", "boards/tdisplay.svg"),
]


def bilder(text):
    """Ersetzt die Bild-Platzhalter des Markdown-Exports durch Abbildungen."""
    def ersetzen(m):
        alt = m.group(1).strip()
        for teil, datei in BILDER:
            if teil in alt:
                return (f'\n<figure><img src="../{datei}" alt="{html.escape(alt)}">'
                        f'<figcaption>{html.escape(alt)}</figcaption></figure>\n')
        raise SystemExit(f"Kein Bild für: {alt}")
    return re.sub(r"^&#91;image:\s*(.*?)\\?\]\s*$", ersetzen, text, flags=re.M)

CSS = r"""
/* KDP mit Anschnitt: Endformat 169,926 x 244,094 mm (6,69 x 9,61 Zoll) + 3,175 mm oben, unten und außen (Bundseite ohne Anschnitt) */
@page { size: 173.101mm 250.444mm; margin: 21.175mm 19.175mm 23.175mm 18mm;
  @bottom-center { content: counter(page); font: 9pt 'Segoe UI', sans-serif; color: #777; } }
@page :right { margin-left: 18mm; margin-right: 19.175mm; }
@page :left { margin-left: 19.175mm; margin-right: 18mm; }
@page leer { @bottom-center { content: none; } }
@page teil { margin: 0; @bottom-center { content: none; } }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font: 10pt/1.5 Cambria, Georgia, serif; color: #222; margin: 0; hyphens: auto; }
h1, h2, h3, h4, .marke, .toc, th, .kopf { font-family: 'Segoe UI', Arial, sans-serif; }
h3 { font-size: 12pt; color: #1f6f43; margin: 1.3em 0 .4em; break-after: avoid; }
h4 { font-size: 10.5pt; margin: 1em 0 .3em; break-after: avoid; }
p { margin: 0 0 .65em; orphans: 3; widows: 3; }
ul, ol { margin: 0 0 .7em; padding-left: 1.3em; }
li { margin-bottom: .2em; }
code { font: 8.6pt Consolas, monospace; background: #f1f1ee; padding: 0 .2em; border-radius: 2px; }
pre { background: #f6f6f3; border-left: 3px solid #1f6f43; padding: 2.5mm 3mm; margin: .4em 0 1em;
      white-space: pre-wrap; word-break: break-word; font-size: 8.2pt; line-height: 1.35; }
pre code { background: none; padding: 0; font-size: inherit; }
table { border-collapse: collapse; width: 100%; margin: .5em 0 1em; font-size: 9pt; break-inside: avoid; }
th { background: #1f6f43; color: #fff; font-weight: 600; text-align: left; padding: 1.6mm 2mm; font-size: 8.8pt; }
td { border-bottom: 1px solid #ddd; padding: 1.4mm 2mm; vertical-align: top; }
tr:nth-child(even) td { background: #f6f8f6; }
blockquote { margin: .6em 0 1em; padding: 2.5mm 4mm; background: #eef5f0; border-left: 3px solid #1f6f43; }
blockquote p:last-child { margin-bottom: 0; }
.hinweis { padding: 2.5mm 4mm; border-radius: 2px; break-inside: avoid; }
.achtung { background: #fdf0e6; border-left: 3px solid #d9711c; }
.tipp { background: #eef5f0; border-left: 3px solid #1f6f43; }
figure { margin: .6em 0 1.2em; break-inside: avoid; text-align: center; }
figure img { width: 100%; }
figcaption { font: 8.5pt 'Segoe UI', sans-serif; color: #666; margin-top: 1.5mm; }
img.kasten { width: 100%; margin: .4em 0 1.2em; break-inside: avoid; }
a { color: #1f6f43; text-decoration: none; }
.neu { break-before: page; }
/* Titelseite */
.titel { page: leer; height: 200mm; display: flex; flex-direction: column; justify-content: space-between; }
.titel .oben { border-top: 6mm solid #1f6f43; padding-top: 14mm; }
.titel h1 { font-size: 30pt; line-height: 1.12; margin: 0; color: #1a1a1a; }
.titel .sub { font: 12pt 'Segoe UI', sans-serif; color: #1f6f43; margin-top: 6mm; }
.titel .autor { font: 600 13pt 'Segoe UI', sans-serif; color: #1a1a1a; margin-top: 18mm; }
.titel .unten { font: 9.5pt 'Segoe UI', sans-serif; color: #555; border-top: 1px solid #ccc; padding-top: 3mm; }
/* Inhaltsverzeichnis */
.toc { page: leer; font-size: 9.6pt; }
.toc h2 { font-size: 20pt; margin: 0 0 6mm; }
.toc .z { display: flex; align-items: baseline; margin: 1.1mm 0; }
.toc .z .t { flex: 0 1 auto; }
.toc .z .f { flex: 1; border-bottom: 1px dotted #aaa; margin: 0 2mm; transform: translateY(-1mm); }
.toc .z .s { flex: 0 0 auto; color: #1f6f43; font-weight: 600; }
.toc .teil { font-weight: 700; color: #1f6f43; margin-top: 4mm; text-transform: uppercase; font-size: 9pt; letter-spacing: .06em; }
.toc .unter { padding-left: 5mm; }
/* Teil-Trennseiten */
.teilseite { page: teil; background: #1f6f43; color: #fff; margin: 0;
  padding: 58mm 23mm 0 23mm; height: 250.444mm; box-sizing: border-box; overflow: hidden; }
.teilseite .nr { font: 600 13pt 'Segoe UI', sans-serif; letter-spacing: .25em; text-transform: uppercase; opacity: .8; }
.teilseite h1 { font-size: 34pt; margin: 3mm 0 10mm; }
.teilseite ul { list-style: none; padding: 0; font: 10.5pt/1.9 'Segoe UI', sans-serif; border-top: 1px solid rgba(255,255,255,.4); padding-top: 4mm; }
/* Kapitelkopf */
.kopf { border-bottom: 2px solid #1f6f43; margin: 0 0 6mm; padding: 8mm 0 3mm; }
.kopf .marke { font: 600 9.5pt 'Segoe UI', sans-serif; letter-spacing: .2em; text-transform: uppercase; color: #1f6f43; }
.kopf h2 { font-size: 21pt; line-height: 1.15; margin: 1.5mm 0 0; }
/* Projektkopf */
.pkopf { background: #1f6f43; color: #fff; margin: 0 0 6mm; padding: 5mm 6mm; border-radius: 2px; display: flex; gap: 5mm; align-items: center; }
.pkopf .pnr { font: 700 30pt/1 'Segoe UI', sans-serif; opacity: .9; min-width: 14mm; text-align: center; }
.pkopf .marke { font: 600 8.5pt 'Segoe UI', sans-serif; letter-spacing: .22em; text-transform: uppercase; opacity: .8; }
.pkopf h2 { font: 600 17pt/1.2 'Segoe UI', sans-serif; margin: 1mm 0 0; }
.weblink { font: 8.8pt 'Segoe UI', sans-serif; color: #555; border-top: 1px dotted #aaa; padding-top: 2mm; margin-top: 4mm; }
.impressum { page: leer; height: 200mm; display: flex; flex-direction: column; justify-content: flex-end;
  font-size: 7.8pt; line-height: 1.42; color: #333; }
.impressum p { margin: 0 0 2.2mm; }
.warnseite { page: leer; }
.warnbox { border: 2.5mm solid #c62828; border-radius: 3mm; padding: 9mm 9mm 6mm; margin-top: 6mm; background: #fff7f6; }
.warnbox .kopfzeile { display: flex; align-items: center; gap: 6mm; margin-bottom: 6mm; }
.warnbox h2 { font: 800 19pt/1.15 'Segoe UI', sans-serif; color: #c62828; margin: 0; }
.warnbox p, .warnbox li { font-size: 10.5pt; }
.warnbox strong { color: #8e1c1c; }
.marker { position: absolute; font-size: 2pt; color: #fff; }
/* Stichwortverzeichnis */
.register { columns: 2; column-gap: 8mm; font: 8.8pt/1.45 'Segoe UI', sans-serif; }
.register .bst { font: 700 11pt 'Segoe UI', sans-serif; color: #1f6f43; border-bottom: 1px solid #cfe0d5;
  margin: 3.5mm 0 1.2mm; break-after: avoid; }
.register .bst:first-child { margin-top: 0; }
.register .e { padding-left: 3mm; text-indent: -3mm; break-inside: avoid; }
.register .e .s { color: #1f6f43; }
/* Rezensionsbitte */
.danke { page: leer; height: 200mm; display: flex; flex-direction: column; justify-content: center; text-align: center; }
.danke .sterne { margin: 0 auto 6mm; align-self: center; }
.danke .url { white-space: nowrap; }
.danke h2 { font: 700 22pt 'Segoe UI', sans-serif; color: #1f6f43; margin: 0 0 7mm; }
.danke p { font-size: 10.5pt; margin: 0 auto 4.5mm; max-width: 112mm; }
.danke .gruss { font: 600 11pt 'Segoe UI', sans-serif; margin-top: 6mm; }
"""


def md2html(text):
    h = markdown.markdown(bilder(text), extensions=["tables", "fenced_code", "sane_lists"])
    # Hinweis-Kästen
    h = re.sub(r"<p><strong>(Achtung|Wichtig|Vorsicht)(:?)</strong>", r'<p class="hinweis achtung"><strong>\1\2</strong>', h)
    h = re.sub(r"<p><strong>(Tipp|Faustregel|Hinweis|Strombudget)(:?)</strong>", r'<p class="hinweis tipp"><strong>\1\2</strong>', h)
    # Zahl und Einheit nicht trennen (außerhalb von Code-Blöcken)
    teile = re.split(r"(<pre>.*?</pre>)", h, flags=re.S)
    for i in range(0, len(teile), 2):
        teile[i] = re.sub(r"(\d) (V|mV|mA|µA|A|W|mm|cm|m|kΩ|Ω|%|€|°C|MB|KB|GB|Bit|Byte|Sekunden|Minuten|Stunden)\b",
                          "\\1\u00a0\\2", teile[i])
    return "".join(teile)


def zerlegen(md):
    """Teilt das Manuskript an Überschriften der Ebenen 1 und 2 (Code-Blöcke ausgenommen)."""
    teile, akt, fence = [], None, False
    for zeile in md.splitlines():
        if zeile.startswith("```"):
            fence = not fence
        m = None if fence else re.match(r"^(#{1,2}) (.+)$", zeile)
        if m:
            akt = {"ebene": len(m.group(1)), "titel": m.group(2).strip(), "zeilen": []}
            teile.append(akt)
        elif akt is not None:
            akt["zeilen"].append(zeile)
    return teile


def projekt_body(nr, text):
    # Kasten "Projekt auf einen Blick" -> Kurzinfo-Grafik mit QR-Code
    zeilen, out, i = text.splitlines(), [], 0
    while i < len(zeilen):
        if zeilen[i].startswith(">") and "Projekt auf einen Blick" in zeilen[i]:
            while i < len(zeilen) and zeilen[i].startswith(">"):
                i += 1
            out.append(f"\n@@KASTEN{nr}@@\n")
            continue
        out.append(zeilen[i])
        i += 1
    h = md2html("\n".join(out))
    h = re.sub(r"<p>@@KASTEN(\d+)@@</p>",
               lambda m: f'<img class="kasten" src="../kasten/projekt-{m.group(1)}.svg" alt="Kurzinfo">', h)
    h += (f'<p class="weblink">Code zum Kopieren und Herunterladen: '
          f'<strong>{WEB}/p{nr}</strong></p>')
    return h


def bauen(seiten=None, marker=False, reg=None):
    md = (SATZ / "manuskript.md").read_text(encoding="utf-8")
    teile = zerlegen(md)
    toc, body, impressum, warnung = [], [], "", ""
    kapitel_in_teil, teil_idx = {}, None
    for idx, t in enumerate(teile):
        if t["ebene"] == 1 and t["titel"].startswith("Teil"):
            teil_idx = idx
            kapitel_in_teil[idx] = []
        elif t["ebene"] == 2 and teil_idx is not None and not t["titel"].startswith("Bevor"):
            kapitel_in_teil[teil_idx].append(t["titel"])

    def mk(key):
        return f'<span class="marker">@@S{key}@@</span>' if marker else ""

    def seite(key):
        return str(seiten.get(key, "")) if seiten else "00"

    for idx, t in enumerate(teile):
        titel, text = t["titel"], "\n".join(t["zeilen"])
        key = f"{idx:03d}"
        if t["ebene"] == 1 and idx == 0:
            continue  # Buchtitel -> eigene Titelseite
        if titel.startswith("Sicherheitshinweis"):
            dreieck = ('<svg width="26mm" height="23mm" viewBox="0 0 100 88"><path d="M50 4 L96 84 H4 Z" '
                       'fill="#f3c623" stroke="#1d1d1f" stroke-width="7" stroke-linejoin="round"/>'
                       '<path d="M42 30 L58 30 L44 52 L56 52 L40 78 L45 56 L36 56 Z" fill="#1d1d1f"/></svg>')
            name = titel.split(":", 1)[-1].strip()
            warnung = (f'<section class="neu warnseite"><div class="warnbox"><div class="kopfzeile">{dreieck}'
                       f'<h2>Achtung!<br>{html.escape(name)}</h2></div>{md2html(text)}</div></section>')
            continue
        if titel.startswith("Hat dir das Buch gefallen"):
            stern = ('<path d="M12 1.5l3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.6 5.6 21.1 7 14l-5.3-5 7.2-.9z" '
                     'fill="#f2b705" transform="translate({x} 0)"/>')
            sterne = (f'<svg class="sterne" width="44mm" height="8.5mm" viewBox="0 0 124 23">'
                      f'{"".join(stern.format(x=i * 25) for i in range(5))}</svg>')
            absaetze = md2html(text).replace('<p>Viel Freude', '<p class="gruss">Viel Freude')
            absaetze = re.sub(r"<strong>(github\.com[^<]*)</strong>", r'<strong class="url">\1</strong>', absaetze)
            body.append(f'<section class="neu danke">{sterne}<h2>{html.escape(titel)}</h2>{absaetze}</section>')
            continue
        if titel == "Über den Autor":
            body.append(register_html(reg, mk("REG")))
            toc.append(("haupt", "Stichwortverzeichnis", "REG"))
        if titel == "Impressum":
            impressum = f'<section class="neu impressum"><div>{md2html(text)}</div></section>'
            continue
        if t["ebene"] == 1 and titel.startswith("Teil"):
            nr, _, name = titel.partition(" – ")
            liste = "".join(f"<li>{html.escape(k)}</li>" for k in kapitel_in_teil[idx])
            body.append(f'<section class="neu teilseite">{mk(key)}<div class="nr">{html.escape(nr)}</div>'
                        f'<h1>{html.escape(name)}</h1><ul>{liste}</ul></section>')
            toc.append(("teil", titel, key))
            intro = md2html(text)
            if intro.strip():
                body.append(f'<section class="neu"><div class="kopf"><div class="marke">{html.escape(nr)}</div>'
                            f'<h2>So arbeitest du mit diesem Teil</h2></div>{intro}</section>')
            continue
        m = re.match(r"^(Kapitel|Projekt) (\d+) – (.+)$", titel)
        if m and m.group(1) == "Projekt":
            nr = int(m.group(2))
            body.append(f'<section class="neu">{mk(key)}<div class="pkopf"><div class="pnr">{nr}</div><div>'
                        f'<div class="marke">Projekt {nr}</div><h2>{html.escape(m.group(3))}</h2></div></div>'
                        f'{projekt_body(nr, text)}</section>')
            toc.append(("unter", f"Projekt {nr} – {m.group(3)}", key))
            continue
        if m:
            marke, name = f"Kapitel {m.group(2)}", m.group(3)
        else:
            marke, name = ("Anhang" if titel == "Anhang" else ""), titel
        inhalt = md2html(text)
        if m and int(m.group(2)) in KAP_MIT_CODE:
            kasten = f'<img class="kasten" src="../kasten/kapitel-{m.group(2)}.svg" alt="Code zum Kapitel">'
            inhalt = inhalt.replace("</p>", "</p>" + kasten, 1)
        body.append(f'<section class="neu">{mk(key)}<div class="kopf"><div class="marke">{html.escape(marke)}</div>'
                    f'<h2>{html.escape(name)}</h2></div>{inhalt}</section>')
        toc.append(("unter" if m or titel.startswith("Bevor") else "haupt", titel, key))

    toc_html = []
    for art, titel, key in toc:
        if art == "teil":
            toc_html.append(f'<div class="z teil"><span class="t">{html.escape(titel)}</span>'
                            f'<span class="f"></span><span class="s">{seite(key)}</span></div>')
        else:
            cls = "z unter" if art == "unter" else "z"
            toc_html.append(f'<div class="{cls}"><span class="t">{html.escape(titel)}</span>'
                            f'<span class="f"></span><span class="s">{seite(key)}</span></div>')

    titelseite = (f'<section class="titel"><div class="oben"><h1>{TITEL.replace(" Grundlagen", "<br>Grundlagen")}</h1>'
                  f'<div class="sub">Vom ersten Blinken bis zum eigenen Smart-Home-Gerät – mit 9 Praxisprojekten</div>'
                  f'<div class="autor">netfire1502</div></div>'
                  f'<div class="unten">Code, Verdrahtung und Downloads zu allen Projekten: <strong>{WEB}</strong></div></section>')
    doc = (f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>{TITEL}</title>'
           f'<style>{CSS}</style></head><body>{titelseite}{impressum}{warnung}'
           f'<section class="neu toc"><h2>Inhalt</h2>{"".join(toc_html)}</section>'
           f'{"".join(body)}</body></html>')
    out = SATZ / "buch.html"
    out.write_text(doc, encoding="utf-8")
    return out


def register_html(reg, marke):
    """Zweispaltiges Stichwortverzeichnis, nach Anfangsbuchstaben gruppiert."""
    def sortkey(e):
        return e.lower().translate(str.maketrans({"ä": "a", "ö": "o", "ü": "u", "ß": "ss", "²": "2"}))
    eintraege = sorted((b for b, _ in register.BEGRIFFE), key=sortkey)
    zeilen, akt = [], None
    for e in eintraege:
        if reg is not None and e not in reg:
            continue
        b = sortkey(e)[0].upper()
        b = "0–9" if b.isdigit() else b
        if b != akt:
            zeilen.append(f'<div class="bst">{b}</div>')
            akt = b
        s = register.bereiche(reg[e]) if reg else "00"
        zeilen.append(f'<div class="e">{html.escape(e)} <span class="s">{s}</span></div>')
    return (f'<section class="neu">{marke}<div class="kopf"><div class="marke">Register</div>'
            f'<h2>Stichwortverzeichnis</h2></div><div class="register">{"".join(zeilen)}</div></section>')


def seitentexte(pdf):
    import pypdfium2 as pdfium
    d = pdfium.PdfDocument(str(pdf))
    texte = [register.normalisieren(d[i].get_textpage().get_text_range()) for i in range(len(d))]
    d.close()
    return texte


def drucken(html_datei, pdf):
    import tempfile, time
    profil = tempfile.mkdtemp(prefix="satz-edge-")
    if pdf.exists():
        pdf.unlink()
    r = subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={profil}",
                    "--print-to-pdf-no-header", f"--print-to-pdf={pdf}", "--virtual-time-budget=8000",
                    html_datei.as_uri()], capture_output=True, text=True, timeout=180)
    for _ in range(60):
        if pdf.exists() and pdf.stat().st_size > 0:
            time.sleep(1)
            return
        time.sleep(1)
    raise RuntimeError(f"Kein PDF erzeugt: {r.returncode} {r.stderr[-800:]}")


def seiten_ermitteln(pdf):
    import pypdfium2 as pdfium
    d, gefunden = pdfium.PdfDocument(str(pdf)), {}
    for i in range(len(d)):
        txt = d[i].get_textpage().get_text_range()
        for key in re.findall(r"@@S(\w{3})@@", txt):
            gefunden.setdefault(key, i + 1)
    d.close()
    return gefunden


if __name__ == "__main__":
    tmp = SATZ / "_durchgang.pdf"
    # 1. Seitenzahlen von Kapiteln und Register-Beginn
    drucken(bauen(marker=True), tmp)
    seiten = seiten_ermitteln(tmp)
    erste = min(v for k, v in seiten.items() if k != "REG")
    reg = register.ermitteln(seitentexte(tmp), erste, seiten["REG"] - 1)
    # 2. mit fertigem Register (kann die Seiten danach verschieben)
    drucken(bauen(marker=True, reg=reg), tmp)
    seiten = seiten_ermitteln(tmp)
    tmp.unlink()
    drucken(bauen(seiten=seiten, reg=reg), PDF)
    # Edge rundet das Seitenformat; alle Seiten auf das exakte KDP-Maß mit Anschnitt bringen
    from pypdf import PdfWriter
    w = PdfWriter(clone_from=str(PDF))
    for seite in w.pages:
        seite.scale_to(173.101 / 25.4 * 72, 250.444 / 25.4 * 72)
    with open(PDF, "wb") as f:
        w.write(f)
    import pypdfium2 as pdfium
    fehlend = [b for b, _ in register.BEGRIFFE if b not in reg]
    print(f"{PDF.name}: {len(pdfium.PdfDocument(str(PDF)))} Seiten, {len(seiten)} Einträge im Inhalt, "
          f"{len(reg)} Stichwörter" + (f", ohne Treffer: {fehlend}" if fehlend else ""))
