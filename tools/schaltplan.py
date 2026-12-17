"""Verdrahtungsbilder im Steckbrett-Stil (angelehnt an Fritzing) als SVG.

Aufruf: python tools/schaltplan.py  -> schaltplan/projekt-N.svg
Das ESP32 DevKit V1 (30 Pins) ist mit seiner echten Pinbelegung gezeichnet.
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT = "'Segoe UI', Arial, sans-serif"

# ESP32 DevKit V1, 30 Pins, Antenne oben, USB unten
LINKS = ["EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25", "D26", "D27",
         "D14", "D12", "D13", "GND", "VIN"]
RECHTS = ["D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "TX2", "RX2",
          "D4", "D2", "D15", "GND", "3V3"]

BX, BW, TOP = 30, 190, 60          # Board links oben, Breite
P = 24                             # Pinabstand
Y0 = TOP + 70                      # y des ersten Pins
RAND = BX + BW                     # Kabel starten am rechten Boardrand

FARBE = {"3V3": "#e53935", "GND": "#333333", "SCL": "#f9a825", "SDA": "#1e88e5",
         "D4": "#fb8c00", "D18": "#43a047", "DIN": "#1e88e5", "CLK": "#f9a825",
         "CS": "#fb8c00", "DC": "#43a047", "RST": "#8e24aa", "BUSY": "#00897b",
         "TX": "#43a047", "RX": "#8e24aa"}


def dunkler(hexfarbe, f=0.6):
    r, g, b = (int(hexfarbe[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


def t(x, y, s, size=12, fill="#222", anchor="start", weight="normal", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" dominant-baseline="middle" paint-order="stroke" stroke="#ffffff" stroke-width="{4 if fill in ('#222', '#555', '#666') else 0}" {extra}>{escape(s)}</text>')


def pin_y(name):
    return Y0 + RECHTS.index(name) * P


def modul_y(k):
    """Modulpins liegen um einen halben Pinabstand versetzt zu den Boardpins."""
    return Y0 + P // 2 + k * P


# ---------------------------------------------------------------- Bauteile
def board():
    h = 70 + 14 * P + 70
    s = [f'<rect x="{BX}" y="{TOP}" width="{BW}" height="{h}" rx="10" fill="#1f2a36" stroke="#0d141b" stroke-width="2"/>']
    # Antenne und Abschirmblech
    mx0, mx1 = BX + 52, BX + BW - 52
    s.append(f'<rect x="{mx0}" y="{TOP + 8}" width="{mx1 - mx0}" height="210" rx="3" fill="#2b3a4a"/>')
    zick = " ".join(f"L{mx0 + 8 + i * 9} {TOP + (18 if i % 2 else 40)}" for i in range(10))
    s.append(f'<path d="M{mx0 + 8} {TOP + 40} {zick}" fill="none" stroke="#c8a24a" stroke-width="2.5"/>')
    s.append(f'<rect x="{mx0 + 4}" y="{TOP + 56}" width="{mx1 - mx0 - 8}" height="150" rx="2" fill="#cfd4d8" stroke="#9aa1a7"/>')
    s.append(t((mx0 + mx1) / 2, TOP + 120, "ESP32", 15, "#4a4a4a", "middle", "bold"))
    s.append(t((mx0 + mx1) / 2, TOP + 140, "WROOM-32", 10, "#5a5a5a", "middle"))
    # Taster EN / BOOT und USB
    for i, lab in enumerate(("EN", "BOOT")):
        x = BX + 62 + i * 46
        s.append(f'<rect x="{x}" y="{TOP + h - 62}" width="20" height="20" rx="3" fill="#ddd" stroke="#888"/>'
                 f'<circle cx="{x + 10}" cy="{TOP + h - 52}" r="6" fill="#555"/>')
        s.append(t(x + 10, TOP + h - 32, lab, 9, "#cfd8dc", "middle"))
    s.append(f'<rect x="{BX + BW / 2 - 22}" y="{TOP + h - 14}" width="44" height="22" rx="4" fill="#b0b5b9" stroke="#777"/>')
    s.append(t(BX + BW / 2, TOP + h + 22, "USB", 10, "#777", "middle"))
    # Pins und Beschriftung
    for i in range(15):
        y = Y0 + i * P
        for x, lab, anchor, lx in ((BX + 6, LINKS[i], "start", BX + 22), (BX + BW - 18, RECHTS[i], "end", BX + BW - 24)):
            s.append(f'<rect x="{x}" y="{y - 6}" width="12" height="12" rx="2" fill="#d4af37" stroke="#8a6d1a"/>'
                     f'<rect x="{x + 4}" y="{y - 2}" width="4" height="4" fill="#5a4510"/>')
            s.append(t(lx, y + 1, lab, 11, "#ffffff", anchor, "bold"))
    s.append(t(BX + BW / 2, TOP - 18, "ESP32 DevKit V1", 15, "#222", "middle", "bold"))
    return "".join(s)


def modul(x, k_start, pins, name, pcb, breite=150, extra_h=0, unter=""):
    y1 = modul_y(k_start) - 26
    y2 = modul_y(k_start + len(pins) - 1) + 26 + extra_h
    s = [f'<rect x="{x}" y="{y1}" width="{breite}" height="{y2 - y1}" rx="8" fill="{pcb}" stroke="{dunkler(pcb)}" stroke-width="2"/>']
    for i, lab in enumerate(pins):
        y = modul_y(k_start + i)
        s.append(f'<circle cx="{x + 12}" cy="{y}" r="6" fill="#d4af37" stroke="#8a6d1a"/><circle cx="{x + 12}" cy="{y}" r="2.5" fill="#5a4510"/>')
        s.append(t(x + 24, y + 1, lab, 11, "#fff", "start", "bold"))
    s.append(t(x + breite / 2, y1 - 14, name, 13, "#222", "middle", "bold"))
    if unter:
        s.append(unter)
    return "".join(s)


def widerstand_senkrecht(x, y1, y2, wert):
    m = (y1 + y2) / 2
    s = [f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#9e9e9e" stroke-width="3"/>',
         f'<rect x="{x - 7}" y="{m - 15}" width="14" height="30" rx="6" fill="#e8d3a2" stroke="#a4875a"/>']
    for i, c in enumerate(("#f9d71c", "#7b1fa2", "#d32f2f", "#c9a227")):   # gelb violett rot gold = 4,7 kΩ
        s.append(f'<rect x="{x - 7}" y="{m - 11 + i * 6}" width="14" height="3" fill="{c}"/>')
    for y in (y1, y2):
        s.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#555"/>')
    s.append(t(x - 12, m, wert, 11, "#222", "end", "bold"))
    return "".join(s)


# ---------------------------------------------------------------- Kabel
def kabel(punkte, farbe, gestrichelt=False):
    d = "M" + " L".join(f"{x} {y}" for x, y in punkte)
    dash = ' stroke-dasharray="10 7"' if gestrichelt else ""
    return (f'<path d="{d}" fill="none" stroke="{dunkler(farbe)}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"{dash}/>'
            f'<path d="{d}" fill="none" stroke="{farbe}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"{dash}/>')


def netze(liste, x_lane0, abstand=30):
    """liste: (name, boardpin, [(x, y), ...], gestrichelt). Jede Leitung bekommt eine senkrechte Spur."""
    s, punkte = [], []
    for i, (name, bpin, ziele, gestr) in enumerate(liste):
        farbe = FARBE[name]
        lx = x_lane0 + i * abstand
        yb = pin_y(bpin)
        ys = [yb] + [y for _, y in ziele]
        s.append(kabel([(RAND - 6, yb), (lx, yb)], farbe, gestr))
        if min(ys) != max(ys):
            s.append(kabel([(lx, min(ys)), (lx, max(ys))], farbe, gestr))
        for zx, zy in ziele:
            s.append(kabel([(lx, zy), (zx, zy)], farbe, gestr))
        # Verbindungspunkte, wo sich mehr als zwei Kabel treffen
        for y in ys:
            if min(ys) < y < max(ys):
                punkte.append(f'<circle cx="{lx}" cy="{y}" r="6" fill="{farbe}" stroke="{dunkler(farbe)}" stroke-width="2"/>')
    return "".join(s + punkte)


def svg(breite, hoehe, titel, inhalt, hinweis):
    hoehe = max(hoehe, TOP + 70 + 14 * P + 70 + 75)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{breite}" height="{hoehe}" viewBox="0 0 {breite} {hoehe}" '
            f'font-family="{FONT}"><rect width="{breite}" height="{hoehe}" fill="#ffffff"/>'
            f'{t(breite - 20, 24, titel, 16, "#1f6f43", "end", "bold")}{inhalt}'
            f'{t(20, hoehe - 18, hinweis, 11, "#666")}</svg>')


# ---------------------------------------------------------------- Projekte
def projekt1():
    lane0 = 262
    mx = lane0 + 6 * 30 + 80
    bme = [modul_y(0), modul_y(1), modul_y(2), modul_y(3)]              # VIN GND SCL SDA
    oled = [modul_y(6), modul_y(7), modul_y(8), modul_y(9)]             # GND VCC SCL SDA
    ds = [modul_y(12), modul_y(13), modul_y(14)]                        # rot gelb schwarz
    tast = [modul_y(18), modul_y(19)]

    teile = [board()]
    teile.append(netze([
        ("GND", "GND", [(mx, bme[1]), (mx, oled[0]), (mx, ds[2]), (mx, tast[1])], False),
        ("3V3", "3V3", [(mx, bme[0]), (mx, oled[1]), (mx, ds[0])], False),
        ("SCL", "D22", [(mx, bme[2]), (mx, oled[2])], False),
        ("SDA", "D21", [(mx, bme[3]), (mx, oled[3])], False),
        ("D4", "D4", [(mx, ds[1])], False),
        ("D18", "D18", [(mx, tast[0])], False),
    ], lane0))
    teile.append(modul(mx, 0, ["VIN", "GND", "SCL", "SDA"], "BME280", "#6a1b9a",
                       unter=f'<rect x="{mx + 92}" y="{bme[1] - 4}" width="22" height="22" rx="2" fill="#d0d0d0" stroke="#888"/>'))
    teile.append(modul(mx, 6, ["GND", "VCC", "SCL", "SDA"], "OLED SSD1306 / SH1106", "#0d47a1", breite=190,
                       unter=f'<rect x="{mx + 70}" y="{oled[0] - 14}" width="108" height="76" rx="3" fill="#050505"/>'
                             + t(mx + 124, oled[1] + 10, "128 × 64", 11, "#4fc3f7", "middle")))
    # DS18B20: Stecker mit drei Adern und Edelstahlfühler
    s = [f'<rect x="{mx}" y="{ds[0] - 20}" width="44" height="{ds[2] - ds[0] + 40}" rx="5" fill="#424242" stroke="#212121" stroke-width="2"/>']
    for y, c, lab in zip(ds, ("#e53935", "#fdd835", "#212121"), ("rot", "gelb", "schwarz")):
        s.append(f'<circle cx="{mx + 12}" cy="{y}" r="6" fill="#d4af37" stroke="#8a6d1a"/>')
        s.append(f'<path d="M{mx + 44} {y} C{mx + 90} {y} {mx + 90} {ds[1]} {mx + 120} {ds[1]}" fill="none" stroke="{c}" stroke-width="4"/>')
        s.append(t(mx + 26, y + 1, lab[0].upper(), 10, "#fff", "middle", "bold"))
    s.append(f'<path d="M{mx + 120} {ds[1]} C{mx + 160} {ds[1]} {mx + 170} {ds[1] + 30} {mx + 200} {ds[1] + 30}" fill="none" stroke="#212121" stroke-width="7"/>')
    s.append(f'<rect x="{mx + 200}" y="{ds[1] + 22}" width="70" height="16" rx="8" fill="#b0bec5" stroke="#78909c"/>')
    s.append(t(mx + 140, ds[0] - 34, "DS18B20 (wasserdicht)", 13, "#222", "middle", "bold"))
    teile.append("".join(s))
    teile.append(widerstand_senkrecht(mx - 40, ds[0], ds[1], "4,7 kΩ"))
    # Taster
    teile.append(f'<rect x="{mx}" y="{tast[0] - 16}" width="64" height="{tast[1] - tast[0] + 32}" rx="5" fill="#455a64" stroke="#263238" stroke-width="2"/>'
                 f'<circle cx="{mx + 42}" cy="{(tast[0] + tast[1]) / 2}" r="13" fill="#212121" stroke="#000"/>'
                 + "".join(f'<circle cx="{mx + 12}" cy="{y}" r="6" fill="#d4af37" stroke="#8a6d1a"/>' for y in tast)
                 + t(mx + 32, tast[0] - 30, "Taster", 13, "#222", "middle", "bold"))
    return svg(mx + 300, tast[1] + 70, "Projekt 1 – Wetterstation", "".join(teile),
               "D22 = GPIO 22 usw. · Kabelfarben nur zur Übersicht · Punkte = Verbindung, Kreuzungen ohne Punkt sind nicht verbunden")


def projekt6():
    lane0 = 262
    pins = ["VCC", "GND", "DIN", "CLK", "CS", "DC", "RST", "BUSY"]
    mx = lane0 + 8 * 26 + 40
    y = [modul_y(i) for i in range(8)]
    teile = [board(), netze([
        ("GND", "GND", [(mx, y[1])], False),
        ("3V3", "3V3", [(mx, y[0])], False),
        ("BUSY", "D4", [(mx, y[7])], False),
        ("RST", "RX2", [(mx, y[6])], False),
        ("DC", "TX2", [(mx, y[5])], False),
        ("CS", "D5", [(mx, y[4])], False),
        ("CLK", "D18", [(mx, y[3])], False),
        ("DIN", "D23", [(mx, y[2])], False),
    ], lane0, 26)]
    teile.append(modul(mx, 0, pins, "E-Paper 2,9\" mit Treiberplatine", "#1565c0", breite=90))
    teile.append(f'<path d="M{mx + 90} {y[3]} h30" stroke="#ccc" stroke-width="10"/>'
                 f'<rect x="{mx + 120}" y="{y[0] - 26}" width="330" height="{y[7] - y[0] + 52}" rx="6" fill="#eceff1" stroke="#90a4ae" stroke-width="2"/>'
                 f'<rect x="{mx + 136}" y="{y[0] - 10}" width="298" height="{y[7] - y[0] + 20}" fill="#f5f5f0" stroke="#b0bec5"/>'
                 + t(mx + 285, y[3], "21,3°", 44, "#222", "middle", "bold")
                 + t(mx + 285, y[5] + 8, "E-Paper 296 × 128", 13, "#555", "middle"))
    return svg(mx + 480, modul_y(14) + 80, "Projekt 6 – E-Paper-Statusboard", "".join(teile),
               "TX2 = GPIO 17, RX2 = GPIO 16, D23 = GPIO 23 usw. · Kabelfarben nur zur Übersicht")


def projekt7():
    lane0 = 262
    mx = lane0 + 4 * 30 + 40
    y = [modul_y(7 + i) for i in range(4)]                              # VCC GND TX RX
    teile = [board(), netze([
        ("GND", "GND", [(mx, y[1])], False),
        ("3V3", "3V3", [(mx, y[0])], False),
        ("TX", "RX2", [(mx, y[2])], False),
        ("RX", "TX2", [(mx, y[3])], True),
    ], lane0)]
    teile.append(modul(mx, 7, ["VCC", "GND", "TX", "RX"], "Lesekopf-Anschluss (TTL)", "#37474f", breite=110))
    kx, ky = mx + 330, (y[0] + y[3]) / 2
    teile.append(f'<path d="M{mx + 110} {ky} C{mx + 200} {ky} {mx + 220} {ky - 90} {kx} {ky - 90}" fill="none" stroke="#212121" stroke-width="8"/>'
                 f'<circle cx="{kx}" cy="{ky - 90}" r="56" fill="#263238" stroke="#000" stroke-width="3"/>'
                 f'<circle cx="{kx}" cy="{ky - 90}" r="40" fill="#455a64"/>'
                 f'<circle cx="{kx - 14}" cy="{ky - 90}" r="7" fill="#b71c1c"/><circle cx="{kx + 14}" cy="{ky - 90}" r="7" fill="#1a237e"/>'
                 + t(kx, ky - 162, "IR-Lesekopf (mit Magnet)", 13, "#222", "middle", "bold")
                 + t(kx, ky - 20, "wird auf den Zähler gesetzt,", 11, "#555", "middle")
                 + t(kx, ky - 4, "Kabel nach unten", 11, "#555", "middle")
                 + t(mx + 130, y[3] + 34, "RX gestrichelt: bei SML nicht nötig", 11, "#555", "start"))
    return svg(kx + 100, modul_y(14) + 80, "Projekt 7 – Stromzähler-Lesekopf", "".join(teile),
               "RX2 = GPIO 16, TX2 = GPIO 17 · beim ESP32-C3: Daten an GPIO 20 · Kabelfarben nur zur Übersicht")


def main():
    ziel = ROOT / "schaltplan"
    ziel.mkdir(exist_ok=True)
    for nr, fn in ((1, projekt1), (6, projekt6), (7, projekt7)):
        (ziel / f"projekt-{nr}.svg").write_text(fn(), encoding="utf-8")
        print("geschrieben:", f"schaltplan/projekt-{nr}.svg")


if __name__ == "__main__":
    main()
