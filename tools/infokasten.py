"""Erzeugt den Infokasten "Projekt auf einen Blick" als druckfertige SVG-Grafik.

Aufbau: Kurzinfo (3 Punkte) oben, links Checkliste (Zeitaufwand, Kosten,
Schwierigkeit) und Material, rechts "Mehr zum Thema" und das QR-Feld.
"""
from html import escape

import qrcode

B = 900                      # Breite in px (SVG-Einheiten)
AKZENT = "#1f6f43"           # Dunkelgrün
GRUND = "#ececec"
TEXT = "#1d1d1f"
MUT = "#555"
FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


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


def _t(x, y, s, size=15, weight="normal", fill=TEXT, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}">{escape(s)}</text>')


def _liste(x, y, eintraege, breite, size=15, zeilenhoehe=20, abstand=6):
    teile = []
    for e in eintraege:
        for i, z in enumerate(_umbruch(e, breite - 18, size)):
            if i == 0:
                teile.append(_t(x, y, "»", size, "bold", AKZENT))
            teile.append(_t(x + 16, y, z, size))
            y += zeilenhoehe
        y += abstand
    return "".join(teile), y


def _icon(art, cx, cy, r=21):
    s = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{AKZENT}"/>']
    if art == "uhr":
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r - 6}" fill="none" stroke="#fff" stroke-width="2.5"/>'
                 f'<path d="M{cx} {cy - 9} V{cy} L{cx + 7} {cy + 5}" fill="none" stroke="#fff" '
                 f'stroke-width="2.5" stroke-linecap="round"/>')
    elif art == "euro":
        s.append(_t(cx, cy + 8, "€", 23, "bold", "#fff", "middle"))
    else:  # Schwierigkeit: drei steigende Balken
        for i, h in enumerate((7, 12, 17)):
            x = cx - 10 + i * 8
            s.append(f'<rect x="{x}" y="{cy + 9 - h}" width="5" height="{h}" rx="1" fill="#fff"/>')
    return "".join(s)


def _qr(url, x, y, groesse):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data(url)
    q.make(fit=True)
    m = q.get_matrix()
    n = len(m)
    z = groesse / n
    pfad = "".join(f"M{x + c * z:.2f} {y + r * z:.2f}h{z:.2f}v{z:.2f}h{-z:.2f}z"
                   for r, zeile in enumerate(m) for c, an in enumerate(zeile) if an)
    return (f'<rect x="{x - 6}" y="{y - 6}" width="{groesse + 12}" height="{groesse + 12}" fill="#fff"/>'
            f'<path d="{pfad}" fill="#000"/>')


def svg(p, url):
    kurz_url = url.replace("https://", "").rstrip("/")
    teile = []

    # Kurzinfo
    teile.append(_t(30, 52, "Kurzinfo", 30, "bold", AKZENT))
    y = 90
    for punkt in p["info"]:
        teile.append(_t(30, y, "»", 20, "bold", AKZENT))
        teile.append(_t(50, y, punkt, 20, "bold"))
        y += 30
    oben = y + 18
    spalte = 455

    # linke Spalte: Checkliste
    teile.append(_t(86, oben + 26, "Checkliste", 24, "bold"))
    zeilen = [("uhr", "Zeitaufwand:", p["dauer"]),
              ("euro", "Kosten:", p["kosten"]),
              ("stufe", "Schwierigkeit:", "●" * p["stufe"] + "○" * (5 - p["stufe"]) + f"  {p['stufe']} von 5")]
    y = oben + 66
    for art, titel, wert in zeilen:
        teile.append(_icon(art, 54, y + 2))
        teile.append(_t(86, y - 2, titel, 15, "bold"))
        teile.append(_t(86, y + 18, wert, 15))
        y += 56
    teile.append(f'<line x1="30" y1="{y}" x2="{spalte - 25}" y2="{y}" stroke="#999" '
                 f'stroke-width="2" stroke-dasharray="1 5" stroke-linecap="round"/>')
    teile.append(_t(86, y + 40, "Material", 24, "bold"))
    material, y_links = _liste(86, y + 72, p["material"], spalte - 110)
    teile.append(material)

    # rechte Spalte: Mehr zum Thema
    x2 = spalte + 25
    teile.append(_t(x2, oben + 26, "Mehr zum Thema", 24, "bold"))
    mehr, y_rechts = _liste(x2, oben + 58, p["mehr"], B - x2 - 30)
    teile.append(mehr)

    qr_g = 112
    hoehe = max(y_links + 10, y_rechts + qr_g + 40, oben + 330)
    # QR-Feld unten rechts
    qy = hoehe - qr_g - 28
    qx = B - 30 - qr_g
    feld_x = x2
    teile.append(f'<rect x="{feld_x}" y="{qy - 6}" width="{qx - feld_x - 22}" height="{qr_g + 12}" '
                 f'rx="6" fill="#fff" stroke="#bbb"/>')
    ax = feld_x + 30
    teile.append(f'<path d="M{ax - 7} {qy + 22} h14 v34 h12 l-19 22 l-19 -22 h12 z" fill="{MUT}"/>')
    tx = feld_x + 64
    teile.append(_t(tx, qy + 34, "Code und Anleitung", 15, "bold"))
    teile.append(_t(tx, qy + 54, "zum Projekt im Web:", 15, "bold"))
    host, _, pfad = kurz_url.partition("/")
    for i, z in enumerate((host + "/", pfad)):
        teile.append(_t(tx, qy + 80 + i * 18, z, 14, "bold", AKZENT))
    teile.append(_qr(url, qx, qy, qr_g))

    # senkrechte Trennlinie
    teile.append(f'<line x1="{spalte}" y1="{oben + 8}" x2="{spalte}" y2="{hoehe - 20}" stroke="#999" '
                 f'stroke-width="2" stroke-dasharray="1 5" stroke-linecap="round"/>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{B}" height="{hoehe}" '
            f'viewBox="0 0 {B} {hoehe}" font-family="{FONT}">'
            f'<rect width="{B}" height="{hoehe}" fill="{GRUND}"/>{"".join(teile)}</svg>')
