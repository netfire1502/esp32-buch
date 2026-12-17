"""Druckfertiges KDP-Cover (Rückseite + Rücken + Vorderseite) als PDF und Vorschau-PNG.

Aufruf: python tools/cover.py   (nach tools/satz.py – die Seitenzahl bestimmt die Rückenbreite)
KDP-Werte: Taschenbuch 6,69 x 9,61 Zoll, Premiumfarbe 0,0596 mm pro Seite, Anschnitt 3,175 mm.
"""
import random, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import boards  # noqa: E402
from projekte import PROJEKTE  # noqa: E402

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SATZ = ROOT / "satz"
BUCH_PDF = SATZ / "ESP32-Grundlagen-und-Praxisbeispiele.pdf"
# Papierstärke pro Seite (KDP): Premiumfarbe 0,002347 in; Schwarz-Weiß/Standardfarbe weiß 0,002252 in
TRIM_B, TRIM_H, ANSCHNITT, PRO_SEITE = 6.69 * 25.4, 9.61 * 25.4, 3.175, 0.002347 * 25.4
GRUEN, DUNKEL, HELL = "#1f6f43", "#14472b", "#cfe3d6"
FONT = "'Segoe UI', Arial, sans-serif"
AUTOR = "netfire1502"
TITEL1, TITEL2 = "Grundlagen und", "Praxisbeispiele"
WEB = "netfire1502.github.io/esp32-buch"
MOTIV = SATZ / "cover-motiv.png"   # optional: textfreies Motiv (Rückseite | Rücken | Vorderseite), nicht im Repo
DPI = 300


def motiv_vorbereiten(panel_b, panel_h):
    """Teilt das Motiv am dunklen Rückenstreifen, rechnet Rück- und Vorderseite auf 300 dpi hoch.
    Liefert (Pfad hinten, Pfad vorne, Rückenfarbe)."""
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(MOTIV).convert("RGB")
    a = np.asarray(im.convert("L"), dtype=float)
    w, h = im.size
    spalten = a[int(h * .25):int(h * .75)].mean(0)
    # erster zusammenhängender dunkler Streifen um die Bildmitte = Buchrücken
    r0 = next(x for x in range(int(w * .4), int(w * .6)) if spalten[x] < 80)
    r1 = r0
    while spalten[r1] < 80:
        r1 += 1
    rgb = np.asarray(im)[int(h * .25):int(h * .75), r0 + 3:r1 - 3].reshape(-1, 3).mean(0)
    farbe = "#%02x%02x%02x" % tuple(int(c) for c in rgb)
    ziel_w, ziel_h = round(panel_b / 25.4 * DPI), round(panel_h / 25.4 * DPI)
    quell_w = round(h * panel_b / panel_h)      # Quellbreite mit dem Seitenverhältnis des Panels
    hinten = im.crop((max(0, r0 - quell_w), 0, r0, h))               # außen (links) beschneiden
    vorne = im.crop((r1 + max(0, (w - r1) - quell_w), 0, w, h))       # zum Rücken hin beschneiden
    pfade = []
    for name, teil in (("hinten", hinten), ("vorne", vorne)):
        gross = teil.resize((ziel_w, ziel_h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
        pfad = SATZ / f"cover-{name}.jpg"
        gross.save(pfad, quality=95, dpi=(DPI, DPI))
        pfade.append(pfad)
    return pfade[0], pfade[1], farbe


def seitenzahl():
    import pypdfium2 as pdfium
    n = len(pdfium.PdfDocument(str(BUCH_PDF)))
    return n + (n % 2)          # KDP zählt immer eine gerade Seitenzahl


def t(x, y, s, size, fill="#fff", weight="normal", anchor="start", extra=""):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{s}</text>')


def leiterbahnen(x0, y0, b, h, seed, farbe="#ffffff", deckung=0.07):
    """Dekoratives Platinenmuster: Bahnen mit 45°-Knicken und Lötaugen."""
    rnd = random.Random(seed)
    s = []
    for _ in range(46):
        x, y = x0 + rnd.uniform(0, b), y0 + rnd.uniform(0, h)
        d = f"M{x:.1f} {y:.1f}"
        for _ in range(rnd.randint(2, 4)):
            richtung = rnd.choice(((1, 0), (0, 1), (-1, 0), (0, -1)))
            lang = rnd.uniform(8, 38)
            x += richtung[0] * lang; y += richtung[1] * lang
            d += f" L{x:.1f} {y:.1f}"
            schraeg = rnd.uniform(3, 9)
            x += schraeg * rnd.choice((-1, 1)) * (1 if richtung[1] else 0) + schraeg * richtung[0]
            y += schraeg * rnd.choice((-1, 1)) * (1 if richtung[0] else 0) + schraeg * richtung[1]
            d += f" L{x:.1f} {y:.1f}"
        s.append(f'<path d="{d}" fill="none" stroke="{farbe}" stroke-opacity="{deckung}" stroke-width="0.9" '
                 f'stroke-linejoin="round"/>'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.6" fill="none" stroke="{farbe}" '
                 f'stroke-opacity="{deckung * 1.4}" stroke-width="0.8"/>')
    return "".join(s)


def board(funktion, x, y, winkel, faktor):
    inhalt, b, h = funktion(0, 0)
    return (f'<g transform="translate({x} {y}) rotate({winkel}) scale({faktor})" filter="url(#schatten)">'
            f'{inhalt}</g>')


def vorderseite(ox, oy, bild=None):
    if bild:
        s = [f'<image href="{bild.as_uri()}" x="{ox}" y="{oy - ANSCHNITT}" width="{TRIM_B + ANSCHNITT}" '
             f'height="{TRIM_H + 2 * ANSCHNITT}" preserveAspectRatio="none"/>']
    else:
        s = [f'<rect x="{ox - ANSCHNITT}" y="{oy - ANSCHNITT}" width="{TRIM_B + 2 * ANSCHNITT}" '
         f'height="{TRIM_H + 2 * ANSCHNITT}" fill="url(#verlauf)"/>',
         leiterbahnen(ox - 5, oy - 5, TRIM_B + 10, TRIM_H + 10, 7)]
    schatten = 'filter="url(#textschatten)"' if bild else ""
    # Titel
    s.append(t(ox + 16, oy + 24, "MIT 9 PRAXISPROJEKTEN · ARDUINO · ESPHOME", 3.9, HELL, "600",
               extra='letter-spacing="0.9"'))
    s.append(f'<rect x="{ox + 16}" y="{oy + 29}" width="22" height="1.4" fill="#f3c623"/>')
    s.append(t(ox + 14, oy + 74, "ESP32", 47, "#fff", "800", extra=f'letter-spacing="-1" {schatten}'))
    s.append(t(ox + 16, oy + 94, TITEL1, 14.5, "#fff", "600", extra=schatten))
    s.append(t(ox + 16, oy + 111, TITEL2, 14.5, "#fff", "600", extra=schatten))
    if bild:   # Boards sind Teil des Motivs; Autor unten rechts auf freier Fläche
        s.append(t(ox + TRIM_B - 14, oy + TRIM_H - 13, AUTOR, 7, "#fff", "600", "end", schatten))
        return "".join(s)
    # Boards
    s.append(board(boards.cyd, ox + 78, oy + 116, 9, 1.0))
    s.append(board(boards.tdisplay, ox + 92, oy + 182, -6, 1.0))
    s.append(board(boards.devkit, ox + 10, oy + 150, -9, 1.55))
    s.append(board(boards.supermini, ox + 63, oy + 206, 14, 1.3))
    # Autor
    s.append(t(ox + 16, oy + TRIM_H - 13, AUTOR, 7, "#fff", "600"))
    return "".join(s)


def ruecken(ox, oy, breite, farbe=DUNKEL):
    s = [f'<rect x="{ox}" y="{oy - ANSCHNITT}" width="{breite}" height="{TRIM_H + 2 * ANSCHNITT}" fill="{farbe}"/>']
    if breite >= 5.5:   # KDP: Rückentext erst ab ausreichender Breite
        cx = ox + breite / 2
        size = min(3.4, breite * 0.55)
        s.append(f'<g transform="translate({cx:.2f} {oy + 12}) rotate(90)">'
                 + t(0, size * 0.36, f'<tspan font-weight="800">ESP32</tspan>  {TITEL1} {TITEL2}', size, "#fff", "600")
                 + "</g>")
        s.append(f'<g transform="translate({cx:.2f} {oy + TRIM_H - 12}) rotate(90)">'
                 + t(0, size * 0.36, AUTOR, size * 0.9, HELL, "600", "end") + "</g>")
    return "".join(s)


def rueckseite(ox, oy, bild=None):
    if bild:
        s = [f'<image href="{bild.as_uri()}" x="{ox - ANSCHNITT}" y="{oy - ANSCHNITT}" width="{TRIM_B + ANSCHNITT}" '
             f'height="{TRIM_H + 2 * ANSCHNITT}" preserveAspectRatio="none"/>']
    else:
        s = [f'<rect x="{ox - ANSCHNITT}" y="{oy - ANSCHNITT}" width="{TRIM_B + ANSCHNITT}" '
             f'height="{TRIM_H + 2 * ANSCHNITT}" fill="#f4f7f5"/>',
             leiterbahnen(ox - 5, oy - 5, TRIM_B + 5, TRIM_H + 10, 11, GRUEN, 0.06),
             f'<rect x="{ox - ANSCHNITT}" y="{oy - ANSCHNITT}" width="{TRIM_B + ANSCHNITT}" height="{ANSCHNITT + 9}" fill="{GRUEN}"/>']
    x, y = ox + 16, oy + 30
    s.append(t(x, y, "Vom ersten Blinken", 7.4, "#1d1d1f", "700"))
    s.append(t(x, y + 9, "zum eigenen Smart-Home-Gerät", 7.4, "#1d1d1f", "700"))
    absatz = [
        "Der ESP32 kostet um die zehn Euro und kann erstaunlich viel: WLAN,",
        "Bluetooth, Sensoren, Displays. Dieses Buch zeigt Schritt für Schritt, wie",
        "du ihn programmierst – erst mit der Arduino IDE, dann mit ESPHome und",
        "Home Assistant. Ohne Elektrotechnikstudium, ohne Cloud und ohne Abo.",
    ]
    y += 20
    for z in absatz:
        s.append(t(x, y, z, 4.0, "#333")); y += 6.0
    y += 5
    s.append(t(x, y, "Das lernst du", 5, GRUEN, "700")); y += 7.5
    for z in ["Grundlagen: Pins, Taster, PWM, Sensoren am I²C-Bus",
              "WLAN, eigener Webserver und MQTT",
              "ESPHome: Geräte in Minuten statt Stunden",
              "Displays: OLED, Farb-TFT mit Touch und E-Paper",
              "Strom sparen mit Deep Sleep, Fehlersuche mit System"]:
        s.append(f'<rect x="{x}" y="{y - 2.6}" width="2.2" height="2.2" fill="{GRUEN}"/>')
        s.append(t(x + 5, y, z, 4.1, "#333")); y += 6.1
    y += 5
    s.append(t(x, y, "9 Projekte zum Nachbauen", 5, GRUEN, "700")); y += 7.5
    spalte = 0
    for i, p in enumerate(PROJEKTE):
        px = x + (i % 2) * 70
        py = y + (i // 2) * 6.6
        s.append(f'<rect x="{px}" y="{py - 3.6}" width="5" height="5" rx="0.8" fill="{GRUEN}"/>')
        s.append(t(px + 2.5, py, str(p["nr"]), 3.4, "#fff", "700", "middle"))
        kurz = p["titel"].replace(" mit dem T-Display S3", "").replace(" – nur das Board", "")
        kurz = kurz.replace("auslesen mit Lesekopf", "auslesen").replace(" mit dem CYD", "")
        s.append(t(px + 7, py, kurz, 3.8, "#333"))
    y += 5 * 6.6 + 6
    s.append(t(x, y, "Code, Verdrahtungspläne und Downloads zu allen Kapiteln:", 3.8, "#555"))
    s.append(t(x, y + 6, WEB, 4.6, GRUEN, "700"))
    # Barcode-Feld (KDP druckt den Barcode selbst ein): 2 x 1,2 Zoll, unten rechts, 0,25 Zoll Abstand
    bb, bh = 50.8, 30.5
    s.append(f'<rect x="{ox + TRIM_B - 6.35 - bb:.2f}" y="{oy + TRIM_H - 6.35 - bh:.2f}" width="{bb}" '
             f'height="{bh}" fill="#fff"/>')
    return "".join(s)


def main():
    seiten = seitenzahl()
    ruecken_b = round(seiten * PRO_SEITE, 2)
    W = round(2 * TRIM_B + ruecken_b + 2 * ANSCHNITT, 2)
    H = round(TRIM_H + 2 * ANSCHNITT, 2)
    hinten_x, oy = ANSCHNITT, ANSCHNITT
    ruecken_x = ANSCHNITT + TRIM_B
    vorne_x = ruecken_x + ruecken_b
    defs = (f'<defs><linearGradient id="verlauf" x1="0" y1="0" x2="0.4" y2="1">'
            f'<stop offset="0" stop-color="{GRUEN}"/><stop offset="1" stop-color="{DUNKEL}"/></linearGradient>'
            '<filter id="schatten" x="-20%" y="-20%" width="140%" height="140%">'
            '<feDropShadow dx="1.2" dy="2" stdDeviation="1.6" flood-color="#000" flood-opacity="0.45"/></filter>'
            '<filter id="textschatten" x="-10%" y="-30%" width="120%" height="160%">'
            '<feDropShadow dx="0.4" dy="0.6" stdDeviation="0.8" flood-color="#000" flood-opacity="0.45"/></filter></defs>')
    if MOTIV.exists():
        bild_h, bild_v, rfarbe = motiv_vorbereiten(TRIM_B + ANSCHNITT, H)
    else:
        bild_h = bild_v = None
        rfarbe = DUNKEL
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" '
           f'font-family="{FONT}">{defs}'
           f'{rueckseite(hinten_x, oy, bild_h)}{vorderseite(vorne_x, oy, bild_v)}{ruecken(ruecken_x, oy, ruecken_b, rfarbe)}</svg>')
    (SATZ / "cover.svg").write_text(svg, encoding="utf-8")
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>@page {{ size: {W}mm {H}mm; margin: 0 }}'
            f'html,body {{ margin:0 }} svg {{ display:block }}</style></head><body>{svg}</body></html>')
    h = SATZ / "cover.html"
    h.write_text(html, encoding="utf-8")
    pdf = SATZ / "ESP32-Grundlagen-und-Praxisbeispiele-Cover.pdf"
    pdf.unlink(missing_ok=True)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={tempfile.mkdtemp()}", f"--print-to-pdf={pdf}", h.as_uri()],
                   capture_output=True, timeout=120)
    for _ in range(30):
        if pdf.exists() and pdf.stat().st_size:
            break
        time.sleep(1)
    time.sleep(1)
    # Edge rundet das Seitenformat; auf das exakte KDP-Maß skalieren
    from pypdf import PdfWriter
    w = PdfWriter(clone_from=str(pdf))
    w.pages[0].scale_to(W / 25.4 * 72, H / 25.4 * 72)
    with open(pdf, "wb") as f:
        w.write(f)
    vorschau(pdf, W, H, vorne_x)
    print(f"Seiten {seiten}, Rücken {ruecken_b} mm, Cover {W} x {H} mm -> {pdf.name}"
          + (" (mit Motiv)" if bild_h else ""))


def vorschau(pdf, W, H, vorne_x):
    """Vorschau des ganzen Covers und Kindle-Cover (Vorderseite ohne Anschnitt) als JPG."""
    import pypdfium2 as pdfium
    seite = pdfium.PdfDocument(str(pdf))[0]
    voll = seite.render(scale=DPI / 72).to_pil().convert("RGB")
    px = voll.width / W
    vorne = voll.crop((round(vorne_x * px), round(ANSCHNITT * px), round((vorne_x + TRIM_B) * px),
                       round((ANSCHNITT + TRIM_H) * px)))
    vorne.save(SATZ / "Cover-vorne-Kindle.jpg", quality=92)
    klein = voll.resize((voll.width // 3, voll.height // 3))
    klein.save(SATZ / "Cover-komplett-Vorschau.jpg", quality=88)


if __name__ == "__main__":
    main()
