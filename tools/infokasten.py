"""Erzeugt den Infokasten "Projekt auf einen Blick" als druckfertige SVG-Grafik.

Tabellenform: grüner Kopfbalken, darunter Zeilen mit Beschriftung links
(Darum geht's, Zeitaufwand, Kosten, Schwierigkeit, Material, Mehr zum Thema)
und als letzte Zeile Link und QR-Code zur Projektseite.
"""
from html import escape

import qrcode

B = 900                      # Breite in px (SVG-Einheiten)
AKZENT = "#1f6f43"           # Dunkelgrün
HELL = "#e8f1eb"             # Beschriftungsspalte
LINIE = "#c9d9ce"
TEXT = "#1d1d1f"
MUT = "#5a5a5a"
FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"

SP = 210                     # Breite der Beschriftungsspalte
PAD = 22                     # Innenabstand
GR = 19                      # Grundschrift
ZH = 27                      # Zeilenhöhe
ERSTE = 36                   # Grundlinie der ersten Textzeile in einer Tabellenzeile
UNTEN = 18                   # Abstand unter der letzten Textzeile


def _umbruch(text, px, size):
    """Einfacher Zeilenumbruch nach geschätzter Zeichenbreite."""
    max_z = max(8, int(px / (size * 0.53)))
    zeilen, akt = [], ""
    for wort in text.split():
        probe = (akt + " " + wort).strip()
        if len(probe) > max_z and akt:
            zeilen.append(akt)
            akt = wort
        else:
            akt = probe
    if akt:
        zeilen.append(akt)
    return zeilen


def _t(x, y, s, size=GR, weight="normal", fill=TEXT, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}">{escape(s)}</text>')


def _punkte(x, y, eintraege, breite, weight="normal"):
    """Liste mit kleinen grünen Quadraten als Aufzählungszeichen; gibt (svg, neue y) zurück."""
    teile = []
    for e in eintraege:
        for i, z in enumerate(_umbruch(e, breite - 22, GR)):
            if i == 0:
                teile.append(f'<rect x="{x}" y="{y - 11}" width="8" height="8" fill="{AKZENT}"/>')
            teile.append(_t(x + 20, y, z, GR, weight))
            y += ZH
    return "".join(teile), y


def _icon(art, cx, cy, r=15):
    s = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{AKZENT}"/>']
    if art == "uhr":
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r - 4.5}" fill="none" stroke="#fff" stroke-width="2"/>'
                 f'<path d="M{cx} {cy - 6.5} V{cy} L{cx + 5} {cy + 3.5}" fill="none" stroke="#fff" '
                 f'stroke-width="2" stroke-linecap="round"/>')
    elif art == "euro":
        s.append(_t(cx, cy + 6, "€", 17, "bold", "#fff", "middle"))
    return "".join(s)


def _qr(url, x, y, groesse):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data(url)
    q.make(fit=True)
    m = q.get_matrix()
    z = groesse / len(m)
    pfad = "".join(f"M{x + c * z:.2f} {y + r * z:.2f}h{z:.2f}v{z:.2f}h{-z:.2f}z"
                   for r, zeile in enumerate(m) for c, an in enumerate(zeile) if an)
    return f'<path d="{pfad}" fill="#000"/>'


def svg(p, url):
    kurz_url = url.replace("https://", "").rstrip("/")
    vx = SP + PAD                      # Beginn der Wertspalte
    vb = B - vx - PAD                  # Breite der Wertspalte
    kopf_h = 50
    teile, zeilen_y = [], []           # zeilen_y: (oben, unten) jeder Tabellenzeile

    # Kopfbalken
    teile.append(f'<rect width="{B}" height="{kopf_h}" fill="{AKZENT}"/>')
    teile.append(_t(PAD, 33, f"PROJEKT {p['nr']}", 17, "bold", "#cfe3d6"))
    teile.append(_t(PAD + 112, 33, "auf einen Blick", 21, "bold", "#fff"))

    y = kopf_h
    inhalt = []

    def zeile(label, hoehe, svg_teile):
        nonlocal y
        zeilen_y.append((y, y + hoehe, label))
        inhalt.append(svg_teile)
        y += hoehe

    # Darum geht's
    oben = y
    s, ende = _punkte(vx, oben + ERSTE, p["info"], vb, "600")
    zeile("Darum geht’s", ende - oben - ZH + UNTEN, s)

    # Zeitaufwand, Kosten, Schwierigkeit
    h = 54
    for art, label, wert in (("uhr", "Zeitaufwand", p["dauer"]), ("euro", "Kosten", p["kosten"])):
        cy = y + h / 2
        zeile(label, h, _icon(art, vx + 15, cy) + _t(vx + 44, cy + 7, wert))
    cy = y + h / 2
    stufe = p["stufe"]
    kaest = "".join(
        f'<rect x="{vx + i * 24}" y="{cy - 9}" width="18" height="18" rx="2" '
        + (f'fill="{AKZENT}"/>' if i < stufe else f'fill="#fff" stroke="{AKZENT}" stroke-width="2"/>')
        for i in range(5))
    zeile("Schwierigkeit", h, kaest + _t(vx + 5 * 24 + 12, cy + 7, f"{stufe} von 5", GR, "normal", MUT))

    # Material, Mehr zum Thema
    for label, eintraege in (("Material", p["material"]), ("Mehr zum Thema", p["mehr"])):
        oben = y
        s, ende = _punkte(vx, oben + ERSTE, eintraege, vb)
        zeile(label, ende - oben - ZH + UNTEN, s)

    # Code und QR
    qr_g = 118
    oben = y
    host, _, pfad = kurz_url.partition("/")
    s = (_t(vx, oben + ERSTE, "Code zum Kopieren, Verdrahtung und", GR)
         + _t(vx, oben + ERSTE + ZH, "Downloads: QR-Code scannen oder", GR)
         + _t(vx, oben + ERSTE + 2 * ZH, "die Adresse eintippen.", GR)
         + _t(vx, oben + ERSTE + 3 * ZH + 12, f"{host}/{pfad}", GR + 1, "bold", AKZENT)
         + _qr(url, B - PAD - qr_g, oben + 18, qr_g))
    zeile("Im Web", qr_g + 36, s)

    hoehe = y
    # Hintergründe und Linien der Tabelle
    raster = [f'<rect x="0" y="{kopf_h}" width="{SP}" height="{hoehe - kopf_h}" fill="{HELL}"/>']
    for i, (o, u, label) in enumerate(zeilen_y):
        if i:
            raster.append(f'<line x1="0" y1="{o}" x2="{B}" y2="{o}" stroke="{LINIE}" stroke-width="1.5"/>')
        raster.append(_t(PAD, o + (ERSTE if u - o > 60 else (u - o) / 2 + 7), label, GR - 1, "bold", AKZENT))
    rahmen = (f'<rect x="1" y="1" width="{B - 2}" height="{hoehe - 2}" fill="none" '
              f'stroke="{AKZENT}" stroke-width="2"/>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{B}" height="{hoehe}" '
            f'viewBox="0 0 {B} {hoehe}" font-family="{FONT}">'
            f'<rect width="{B}" height="{hoehe}" fill="#fff"/>{"".join(raster)}'
            f'{"".join(teile)}{"".join(inhalt)}{rahmen}</svg>')


def kapitel_svg(k, url):
    """Kleiner Kasten für die Kapitel aus Teil I: Dateiliste, Link und QR-Code."""
    kurz_url = url.replace("https://", "").rstrip("/")
    kopf_h, qr_g = 44, 104
    teile = [f'<rect width="{B}" height="{kopf_h}" fill="{AKZENT}"/>',
             _t(PAD, 29, f"KAPITEL {k['nr']}", 16, "bold", "#cfe3d6"),
             _t(PAD + 100, 29, "Code zum Kopieren und Herunterladen", 19, "bold", "#fff")]
    namen = [d.split("/")[-1] for d, _ in k["dateien"]]
    y = kopf_h + ERSTE
    breite = B - 2 * PAD - qr_g - 30
    spalte = PAD + 20 + int(max(len(n) for n in namen) * (GR - 1) * 0.58) + 18
    for (pfad, text), name in zip(k["dateien"], namen):
        teile.append(f'<rect x="{PAD}" y="{y - 11}" width="8" height="8" fill="{AKZENT}"/>')
        teile.append(_t(PAD + 20, y, name, GR - 1, "bold"))
        teile.append(_t(spalte, y, text, GR - 1, "normal", MUT))
        y += ZH
    y_url = max(y + 12, kopf_h + 18 + qr_g - 6)
    teile.append(_t(PAD, y_url, kurz_url, GR + 1, "bold", AKZENT))
    hoehe = max(y_url + UNTEN + 4, kopf_h + qr_g + 36)
    teile.append(_qr(url, B - PAD - qr_g, kopf_h + 18, qr_g))
    rahmen = (f'<rect x="1" y="1" width="{B - 2}" height="{hoehe - 2}" fill="none" '
              f'stroke="{AKZENT}" stroke-width="2"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{B}" height="{hoehe}" '
            f'viewBox="0 0 {B} {hoehe}" font-family="{FONT}">'
            f'<rect width="{B}" height="{hoehe}" fill="#fff"/>{"".join(teile)}{rahmen}</svg>')
