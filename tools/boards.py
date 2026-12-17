"""Zeichnet die im Buch verwendeten Boards als SVG (Einheit: Millimeter).

Ergebnis in boards/:
  uebersicht.svg  – alle vier Boards im Maßstab 1:1 (Breite 136 mm = Satzspiegel)
  devkit.svg, cyd.svg, tdisplay.svg – Einzelansichten mit Beschriftung
Vereinfachte Darstellung; Details unterscheiden sich je nach Hersteller-Version.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "boards"
FONT = "'Segoe UI', Arial, sans-serif"
AKZENT = "#1f6f43"


def t(x, y, s, size=2.2, fill="#222", weight="normal", anchor="start", rot=None):
    tr = f' transform="rotate({rot} {x} {y})"' if rot is not None else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{tr}>{s}</text>')


def pins(x0, y, anzahl, rand=True):
    s = []
    for i in range(anzahl):
        x = x0 + i * 2.54
        s.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="0.85" fill="#d4a93a"/>'
                 f'<circle cx="{x:.2f}" cy="{y:.2f}" r="0.42" fill="#222"/>')
    return "".join(s)


def taste(x, y, groesse=3.2):
    g = groesse
    return (f'<rect x="{x - g/2:.2f}" y="{y - g/2:.2f}" width="{g}" height="{g}" rx="0.3" fill="#d9d9d9" stroke="#888" stroke-width="0.15"/>'
            f'<circle cx="{x}" cy="{y}" r="{g * 0.3:.2f}" fill="#333"/>')


def usb_c(x, y, h=9, b=7.4):
    """USB-C-Buchse, ragt nach links über die Kante (x = Platinenkante)."""
    return (f'<rect x="{x - 1.2:.2f}" y="{y - h/2:.2f}" width="{b}" height="{h}" rx="1.2" fill="#c9c9c9" stroke="#8a8a8a" stroke-width="0.2"/>'
            f'<rect x="{x - 1.2:.2f}" y="{y - h/2 + 2.4:.2f}" width="1.6" height="{h - 4.8:.2f}" rx="0.6" fill="#555"/>')


def led(x, y, farbe):
    return (f'<rect x="{x - 0.8:.2f}" y="{y - 0.5:.2f}" width="1.6" height="1.0" fill="#f2f2f2" stroke="#999" stroke-width="0.1"/>'
            f'<rect x="{x - 0.35:.2f}" y="{y - 0.45:.2f}" width="0.7" height="0.9" fill="{farbe}"/>')


def chip(x, y, b, h, text="", size=1.4):
    return (f'<rect x="{x:.2f}" y="{y:.2f}" width="{b}" height="{h}" rx="0.3" fill="#2b2b2b"/>'
            + (t(x + b/2, y + h/2 + size*0.35, text, size, "#bbb", anchor="middle") if text else ""))


def antenne_trace(x, y, b, h):
    """Mäander-Antenne auf der Platine."""
    d, n = f"M{x + 0.8:.2f} {y + h - 0.8:.2f}", 7
    for i in range(n):
        xx = x + 0.8 + i * (b - 1.6) / n
        d += f" V{y + 0.8 if i % 2 == 0 else y + h - 0.8:.2f} H{xx + (b - 1.6)/n:.2f}"
    return f'<path d="{d}" fill="none" stroke="#e0c068" stroke-width="0.5"/>'


# ---------------------------------------------------------------- Boards
def devkit(ox, oy, beschriftung=False):
    """ESP32 DevKit V1, 30 Pins, 51,5 x 28 mm. USB links, Antenne rechts."""
    B, H = 51.5, 28.3
    s = [f'<rect x="{ox}" y="{oy}" width="{B}" height="{H}" rx="1.2" fill="#1d1d1d"/>']
    # Funkmodul ESP32-WROOM-32 (rechts), Antennenteil am Rand
    mx, my, mb, mh = ox + B - 25.5 + 0.5, oy + (H - 18) / 2, 25.5, 18
    s.append(f'<rect x="{mx:.2f}" y="{my:.2f}" width="{mb}" height="{mh}" rx="0.6" fill="#2f4a8a"/>')
    s.append(antenne_trace(mx + mb - 6.2, my + 0.8, 5.6, mh - 1.6))
    s.append(f'<rect x="{mx + 1:.2f}" y="{my + 1.2:.2f}" width="17.6" height="15.6" rx="0.4" fill="#c7c9cc" stroke="#9a9ca0" stroke-width="0.2"/>')
    s.append(t(mx + 9.8, my + 8.4, "ESP32-WROOM-32", 1.55, "#555", "bold", "middle"))
    s.append(t(mx + 9.8, my + 10.6, "Wi-Fi + BT", 1.3, "#777", anchor="middle"))
    # USB, Tasten, LEDs, Regler, USB-Wandler
    s.append(usb_c(ox, oy + H / 2))
    s.append(taste(ox + 4.0, oy + 4.6))       # EN (oben)
    s.append(taste(ox + 4.0, oy + H - 4.6))   # BOOT (unten)
    s.append(t(ox + 4.0, oy + 8.6, "EN", 1.3, "#ddd", anchor="middle"))
    s.append(t(ox + 4.0, oy + H - 7.4, "BOOT", 1.3, "#ddd", anchor="middle"))
    s.append(led(ox + 10.5, oy + 10.6, "#e23b2e"))
    s.append(led(ox + 10.5, oy + 17.7, "#2f6fe2"))
    s.append(chip(ox + 13.2, oy + 9.3, 5, 9.7, "CP2102", 1.1))
    s.append(chip(ox + 8.2, oy + 12.6, 3, 3))
    # Stiftleisten
    s.append(pins(ox + 7.95, oy + 1.6, 15))
    s.append(pins(ox + 7.95, oy + H - 1.6, 15))
    if beschriftung:
        oben = ["VIN", "GND", "D13", "D12", "D14", "D27", "D26", "D25", "D33", "D32", "D35", "D34", "VN", "VP", "EN"]
        unten = ["3V3", "GND", "D15", "D2", "D4", "RX2", "TX2", "D5", "D18", "D19", "D21", "RX0", "TX0", "D22", "D23"]
        for i, (a, b) in enumerate(zip(oben, unten)):
            x = ox + 7.95 + i * 2.54
            s.append(t(x + 0.45, oy - 1.0, a, 1.25, "#444", rot=-90))
            fett = "bold" if b == "D4" else "normal"
            farbe = AKZENT if b == "D4" else "#444"
            s.append(t(x - 0.45, oy + H + 1.0, b, 1.25, farbe, fett, anchor="end", rot=-90))
    return "".join(s), B, H


def supermini(ox, oy):
    """ESP32-C3 SuperMini, 22,5 x 18 mm."""
    B, H = 22.5, 18
    s = [f'<rect x="{ox}" y="{oy}" width="{B}" height="{H}" rx="1" fill="#1d2f6b"/>',
         usb_c(ox, oy + H / 2, 8.6, 7.2),
         taste(ox + 9.0, oy + 5.0, 2.6), taste(ox + 9.0, oy + H - 5.0, 2.6),
         chip(ox + 11.8, oy + 6.5, 5, 5, "C3", 1.3),
         f'<rect x="{ox + B - 4.2:.2f}" y="{oy + 4:.2f}" width="3" height="10" rx="0.3" fill="#e9e1cf" stroke="#b9ad8f" stroke-width="0.15"/>',
         led(ox + 17.8, oy + 9, "#2f6fe2"),
         pins(ox + 2.36, oy + 1.4, 8), pins(ox + 2.36, oy + H - 1.4, 8)]
    return "".join(s), B, H


def cyd(ox, oy, beschriftung=False):
    """ESP32-2432S028R, 86 x 50 mm, Vorderseite mit 2,8-Zoll-Display."""
    B, H = 86, 50
    s = [f'<rect x="{ox}" y="{oy}" width="{B}" height="{H}" rx="1.5" fill="#f3c623" stroke="#c99f10" stroke-width="0.3"/>']
    for hx, hy in ((3, 3), (B - 3, 3), (3, H - 3), (B - 3, H - 3)):
        s.append(f'<circle cx="{ox + hx}" cy="{oy + hy}" r="1.6" fill="#fff" stroke="#c99f10" stroke-width="0.3"/>')
    dx, dy, db, dh = ox + 6.5, oy + 1.5, 69, 47
    s.append(f'<rect x="{dx}" y="{dy}" width="{db}" height="{dh}" rx="0.6" fill="#111"/>')
    s.append(f'<rect x="{dx + 2.5}" y="{dy + 1.9}" width="57.6" height="43.2" fill="#1b2a3a"/>')
    # angedeutete Oberfläche
    s.append(f'<rect x="{dx + 6}" y="{dy + 6}" width="23" height="15" rx="1.5" fill="#6b4f2a"/>'
             f'<rect x="{dx + 31.5}" y="{dy + 6}" width="23" height="15" rx="1.5" fill="#2e6b3a"/>'
             f'<rect x="{dx + 6}" y="{dy + 24}" width="23" height="15" rx="1.5" fill="#2a4f7a"/>'
             f'<rect x="{dx + 31.5}" y="{dy + 24}" width="23" height="15" rx="1.5" fill="#777"/>')
    s.append(f'<circle cx="{ox + B - 5.2}" cy="{oy + H / 2}" r="1.3" fill="#c98a4a" stroke="#7a5022" stroke-width="0.3"/>')
    if beschriftung:
        s.append(t(dx + 31.3, dy + dh + 1.0, "", 1))
    return "".join(s), B, H


def tdisplay(ox, oy):
    """LilyGO T-Display S3, 62 x 26 mm, 1,9-Zoll-Display."""
    B, H = 62, 26
    s = [f'<rect x="{ox}" y="{oy}" width="{B}" height="{H}" rx="1.6" fill="#1a1a1a"/>',
         usb_c(ox, oy + H / 2, 8.8, 7.4),
         f'<rect x="{ox + 9}" y="{oy + 1.4}" width="{B - 10.5}" height="{H - 2.8}" rx="0.6" fill="#0d0d0d" stroke="#333" stroke-width="0.2"/>',
         f'<rect x="{ox + 13}" y="{oy + 2.2}" width="42.7" height="21.6" fill="#1b2a3a"/>',
         # angedeutete Abfahrtszeilen
         ]
    for i in range(4):
        y = oy + 4.5 + i * 5
        s.append(f'<rect x="{ox + 15}" y="{y}" width="5" height="3" rx="0.4" fill="#f3c623"/>'
                 f'<rect x="{ox + 21.5}" y="{y + 0.7}" width="24" height="1.6" fill="#cfd8e0"/>'
                 f'<rect x="{ox + 48.5}" y="{y + 0.7}" width="5" height="1.6" fill="#7fd08a"/>')
    # seitliche Tasten (GPIO 0 oben, GPIO 14 unten) nahe USB
    for y in (oy - 0.9, oy + H - 0.3):
        s.append(f'<rect x="{ox + 4.2}" y="{y:.2f}" width="3.4" height="1.2" rx="0.3" fill="#bbb" stroke="#777" stroke-width="0.1"/>')
    return "".join(s), B, H


# ---------------------------------------------------------------- Ausgaben
def svg_datei(name, breite, hoehe, inhalt):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{breite}mm" height="{hoehe}mm" '
        f'viewBox="0 0 {breite} {hoehe}" font-family="{FONT}">'
        f'<rect width="{breite}" height="{hoehe}" fill="#fff"/>{inhalt}</svg>', encoding="utf-8")


def marke(x, y, n):
    return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.75" fill="{AKZENT}" stroke="#fff" stroke-width="0.35"/>'
            + t(x, y + 0.75, str(n), 2.1, "#fff", "bold", "middle"))


def legende(x, y, eintraege, spalten=2, breite=48, zeile=4.2):
    s = []
    pro = (len(eintraege) + spalten - 1) // spalten
    for i, text in enumerate(eintraege):
        cx = x + (i // pro) * breite
        cy = y + (i % pro) * zeile
        s.append(marke(cx + 1.75, cy, i + 1))
        s.append(t(cx + 4.6, cy + 0.8, text, 2.3))
    return "".join(s)


def uebersicht():
    s = []
    # Reihe 1: CYD + SuperMini, Reihe 2: DevKit + T-Display S3
    a, _, _ = cyd(1.5, 6); s.append(a)
    s.append(t(1.5, 3.6, "Cheap Yellow Display (ESP32-2432S028R) · 86 × 50 mm", 2.3, "#222", "bold"))
    a, _, _ = supermini(101, 22); s.append(a)
    s.append(t(99.3, 16.2, "ESP32-C3 SuperMini", 2.3, "#222", "bold"))
    s.append(t(99.3, 19.6, "22,5 × 18 mm", 2.3, "#222", "bold"))
    a, _, _ = devkit(4, 66); s.append(a)
    s.append(t(1.5, 63.6, "ESP32 DevKit V1 · 51,5 × 28 mm", 2.3, "#222", "bold"))
    a, _, _ = tdisplay(70, 67); s.append(a)
    s.append(t(68.5, 63.6, "LilyGO T-Display S3 · 62 × 26 mm", 2.3, "#222", "bold"))
    # Maßstab
    s.append(f'<path d="M1.5 104 h50 M1.5 102.8 v2.4 M51.5 102.8 v2.4" stroke="#444" stroke-width="0.35"/>')
    for i in range(1, 5):
        s.append(f'<path d="M{1.5 + i * 10} 103.3 v1.4" stroke="#444" stroke-width="0.25"/>')
    s.append(t(54, 105, "5 cm · Maßstab 1:1 – leg dein Board einfach auf die Seite", 2.2, "#555"))
    svg_datei("uebersicht.svg", 136, 108, "".join(s))


def devkit_detail():
    ox, oy = 24, 9
    a, B, H = devkit(ox, oy, beschriftung=True)
    s = [a,
         marke(ox + 13.2, oy + 21.2, 1),          # blaue LED
         marke(ox + 13.2, oy + 7.1, 2),           # rote LED
         marke(ox + 7.6, oy + H - 4.6, 3),        # BOOT
         marke(ox + 7.6, oy + 4.6, 4),            # EN
         marke(ox - 4.2, oy + H / 2 + 6.2, 5),    # USB
         f'<path d="M{ox + 7.95 + 4 * 2.54:.2f} {oy + H + 4.6:.2f} v1.4" stroke="{AKZENT}" stroke-width="0.3"/>',
         marke(ox + 7.95 + 4 * 2.54, oy + H + 7.8, 6),  # D4
         marke(ox + 21.6, oy + 14.2, 7),          # CP2102
         marke(ox + B - 13.5, oy + 21.5, 8),      # Modul
         marke(ox + B + 3.4, oy + 6, 9)]          # Antenne
    s.append(legende(4, oy + H + 17, [
        "Blaue LED, schaltbar (GPIO 2)", "Rote LED: Strom liegt an", "BOOT-Taste (GPIO 0)",
        "EN-Taste: Neustart", "USB: Strom und Programmieren", "Touch-fähiger Pin D4 (GPIO 4)",
        "USB-Seriell-Wandler", "Funkmodul mit ESP32-Chip", "Antenne – nicht mit Metall verdecken"],
        spalten=2, breite=47))
    svg_datei("devkit.svg", 100, 76, "".join(s))


def cyd_detail():
    ox, oy = 7, 3
    a, B, H = cyd(ox, oy); s = [a,
        marke(ox + 40, oy + 25, 1),
        marke(ox + B - 5.2, oy + H / 2 - 4.2, 2),
        marke(ox + 3, oy + 7.2, 3)]
    s.append(legende(4, oy + H + 6, [
        "2,8-Zoll-Touchdisplay, 320 × 240 Pixel", "Lichtsensor (für automatisches Dimmen)",
        "Befestigungslöcher für M3-Schrauben"], spalten=2, breite=50))
    s.append(t(4, oy + H + 16, "Rückseite: ESP32-Modul, Micro-USB, Tasten BOOT und RST, RGB-LED,", 2.2, "#555"))
    s.append(t(4, oy + H + 19.3, "microSD-Steckplatz und Stecker für Sensoren und Lautsprecher.", 2.2, "#555"))
    svg_datei("cyd.svg", 100, 75, "".join(s))


def tdisplay_detail():
    ox, oy = 20, 6
    a, B, H = tdisplay(ox, oy); s = [a,
        marke(ox + 5.9, oy - 3.6, 1),
        marke(ox + 5.9, oy + H + 3.6, 2),
        marke(ox - 4.4, oy + H / 2 + 6.2, 3),
        marke(ox + B + 3.4, oy + 6, 4)]
    s.append(legende(4, oy + H + 11, [
        "Taste GPIO 0 (auch BOOT)", "Taste GPIO 14", "USB-C: Strom und Programmieren",
        "1,9-Zoll-Farbdisplay, 320 × 170 Pixel"], spalten=2, breite=46))
    s.append(t(4, oy + H + 21.5, "Rückseite: ESP32-S3 mit 16 MB Flash und 8 MB PSRAM, Reset-Taste, Akkuanschluss.", 2.2, "#555"))
    svg_datei("tdisplay.svg", 100, 56, "".join(s))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    uebersicht(); devkit_detail(); cyd_detail(); tdisplay_detail()
    print("boards/:", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))
