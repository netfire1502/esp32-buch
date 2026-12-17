"""Baut die Webseite (docs/) und die QR-Codes (qr/) aus projekte/ und grundlagen/.

Aufruf (im Repo-Ordner):
    python tools/build.py

Der GitHub-Benutzername steht in tools/config.json. Nach jeder Änderung an
einer Projektdatei das Skript erneut laufen lassen und committen.
"""
import html
import json
import shutil
from pathlib import Path

import qrcode
import qrcode.image.svg

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "tools" / "config.json").read_text(encoding="utf-8"))
USER = CFG.get("github_user") or "BENUTZERNAME"
REPO = CFG.get("repo", "esp32-buch")
BASE = f"https://{USER.lower()}.github.io/{REPO}/"
REPO_URL = f"https://github.com/{USER}/{REPO}"

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from projekte import PROJEKTE  # noqa: E402
from grundlagen import KAPITEL  # noqa: E402
import infokasten  # noqa: E402

CSS = """
:root{--bg:#fff;--fg:#1d1d1f;--mut:#6e6e73;--card:#f5f5f7;--code:#f0f0f2;--acc:#0a7d32;--bd:#d2d2d7}
@media (prefers-color-scheme:dark){:root{--bg:#121212;--fg:#ececec;--mut:#a0a0a5;--card:#1e1e20;--code:#1a1a1c;--acc:#5bd17a;--bd:#3a3a3c}}
*{box-sizing:border-box}body{margin:0;font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--fg)}
main{max-width:860px;margin:0 auto;padding:20px 16px 60px}a{color:var(--acc)}
h1{font-size:1.6rem;margin:.2em 0}.mut{color:var(--mut)}
.box{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:12px 16px;margin:16px 0}
.box b{display:inline-block;min-width:110px}
.datei{margin:24px 0}.kopf{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:6px}
.kopf h2{font-size:1.05rem;margin:0;flex:1;font-family:ui-monospace,Consolas,monospace;word-break:break-all}
button,.btn{font:inherit;font-size:.95rem;padding:8px 14px;border-radius:8px;border:1px solid var(--bd);background:var(--card);color:var(--fg);cursor:pointer;text-decoration:none}
button.haupt{background:var(--acc);border-color:var(--acc);color:#fff;font-weight:600}
pre{background:var(--code);border:1px solid var(--bd);border-radius:10px;padding:12px;overflow:auto;font:13px/1.45 ui-monospace,Consolas,monospace;max-height:70vh;margin:0}
ul.liste{list-style:none;padding:0}ul.liste li{margin:10px 0}ul.liste a{display:block;background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:12px 16px;text-decoration:none;color:var(--fg)}
ul.liste a strong{color:var(--acc)}footer{margin-top:40px;font-size:.85rem}
"""

JS = """
function kopieren(id, knopf){
  const text = document.getElementById(id).textContent;
  const fertig = () => { const alt = knopf.textContent; knopf.textContent = 'Kopiert ✓';
                         setTimeout(() => knopf.textContent = alt, 1800); };
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(fertig);
  } else {
    const ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta);
    ta.select(); document.execCommand('copy'); ta.remove(); fertig();
  }
}
"""


def punkte(stufe):
    return "●" * stufe + "○" * (5 - stufe) + f" {stufe} von 5"


def seite(titel, inhalt, tiefe):
    zurueck = "../" * tiefe
    return f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(titel)} – ESP32 Grundlagen und Praxisbeispiele</title>
<style>{CSS}</style><script>{JS}</script></head>
<body><main>
<p class="mut"><a href="{zurueck}">ESP32 Grundlagen und Praxisbeispiele</a> · Code zum Buch</p>
{inhalt}
<footer class="mut">Quellcode und Fehlermeldungen: <a href="{REPO_URL}">{REPO_URL}</a></footer>
</main></body></html>
"""


def dateien_von(p):
    ordner = ROOT / "projekte" / p["ordner"]
    # ESPHome-Konfiguration zuerst, dann Home-Assistant-Dateien
    return sorted((f for f in ordner.iterdir() if f.suffix in (".yaml", ".yml")),
                  key=lambda f: (f.name.startswith("home-assistant"), f.name))


def baue_projektseite(p, ziel):
    teile = [f"<h1>Projekt {p['nr']} – {html.escape(p['titel'])}</h1>",
             f"<p>{html.escape(p['kurz'])}</p>",
             '<div class="box">'
             f"<div><b>Kosten:</b> {p['kosten']}</div>"
             f"<div><b>Dauer:</b> {p['dauer']}</div>"
             f"<div><b>Schwierigkeit:</b> {punkte(p['stufe'])}</div></div>",
             '<p class="mut">So geht’s: In ESPHome ein neues Gerät anlegen, im Editor alles markieren und '
             'durch den kopierten Code ersetzen. WLAN-Daten kommen aus deiner <code>secrets.yaml</code> '
             f'(<a href="../secrets.yaml.beispiel">Vorlage</a>).</p>']
    plan = ROOT / "schaltplan" / f"projekt-{p['nr']}.svg"
    if plan.exists():
        shutil.copy(plan, ziel / "verdrahtung.svg")
        teile.append('<section class="datei"><div class="kopf"><h2>Verdrahtung</h2></div>'
                     '<a href="verdrahtung.svg"><img src="verdrahtung.svg" alt="Verdrahtungsplan" '
                     'style="width:100%;height:auto;background:#fff;border-radius:10px;border:1px solid var(--bd)"></a>'
                     '<p class="mut">Antippen zum Vergrößern.</p></section>')
    for i, f in enumerate(dateien_von(p)):
        code = f.read_text(encoding="utf-8")
        shutil.copy(f, ziel / f.name)
        art = "Home Assistant" if f.name.startswith("home-assistant") else "ESPHome"
        teile.append(
            f'<section class="datei"><div class="kopf"><h2>{html.escape(f.name)}</h2>'
            f'<span class="mut">{art}</span></div>'
            f'<div class="kopf"><button class="haupt" onclick="kopieren(\'c{i}\', this)">Code kopieren</button>'
            f'<a class="btn" href="{html.escape(f.name)}" download>Datei herunterladen</a></div>'
            f'<pre id="c{i}">{html.escape(code)}</pre></section>')
    (ziel / "index.html").write_text(seite(f"Projekt {p['nr']}", "\n".join(teile), 1), encoding="utf-8")


ARDUINO_HINWEIS = (
    '<p class="mut">So geht’s mit Arduino: <code>.ino</code>-Datei herunterladen und in der Arduino IDE öffnen. '
    'Die IDE fragt, ob sie dafür einen gleichnamigen Ordner anlegen soll – einfach bestätigen. '
    'Oder: neuen Sketch anlegen, alles markieren und durch den kopierten Code ersetzen. '
    'Sketches mit <code>#include "secrets.h"</code> brauchen die Datei <code>secrets.h</code> im selben Ordner '
    '(in der IDE über das Pfeil-Menü rechts oben: „Neuer Tab“ → <code>secrets.h</code>).</p>')
ESPHOME_HINWEIS = (
    '<p class="mut">So geht’s mit ESPHome: neues Gerät anlegen, im Editor alles markieren und durch den '
    'kopierten Code ersetzen. WLAN-Daten kommen aus deiner <code>secrets.yaml</code> '
    '(<a href="../secrets.yaml.beispiel">Vorlage</a>).</p>')


def baue_kapitelseite(k, ziel):
    quelle = ROOT / "grundlagen" / k["ordner"]
    teile = [f"<h1>Kapitel {k['nr']} – {html.escape(k['titel'])}</h1>",
             f'<p>Der Code aus Kapitel {k["nr"]} des Buchs. Alle Beispiele sind für das ESP32 DevKit V1 geschrieben '
             'und mit dem Arduino-ESP32-Core 3.x bzw. ESPHome geprüft.</p>']
    arten = {d.split(".")[-1] for d, _ in k["dateien"]}
    if arten & {"ino", "h"}:
        teile.append(ARDUINO_HINWEIS)
    if "yaml" in arten:
        teile.append(ESPHOME_HINWEIS)
    for i, (pfad, text) in enumerate(k["dateien"]):
        f = quelle / pfad
        code = f.read_text(encoding="utf-8")
        (ziel / pfad).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, ziel / pfad)
        art = "ESPHome" if f.suffix == ".yaml" else "Arduino"
        teile.append(
            f'<section class="datei"><div class="kopf"><h2>{html.escape(pfad)}</h2>'
            f'<span class="mut">{art} · {html.escape(text)}</span></div>'
            f'<div class="kopf"><button class="haupt" onclick="kopieren(\'c{i}\', this)">Code kopieren</button>'
            f'<a class="btn" href="{html.escape(pfad)}" download>Datei herunterladen</a></div>'
            f'<pre id="c{i}">{html.escape(code)}</pre></section>')
    (ziel / "index.html").write_text(seite(f"Kapitel {k['nr']}", "\n".join(teile), 1), encoding="utf-8")


def qr_dateien(url, name):
    qr_dir = ROOT / "qr"
    qr_dir.mkdir(exist_ok=True)
    kwargs = dict(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2)
    qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, **kwargs).save(str(qr_dir / f"{name}.svg"))
    qrcode.make(url, box_size=20, **kwargs).save(str(qr_dir / f"{name}.png"))


def baue_qr(p):
    url = f"{BASE}p{p['nr']}/"
    qr_dir = ROOT / "qr"
    qr_dir.mkdir(exist_ok=True)
    kwargs = dict(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2)
    svg = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, **kwargs)
    svg.save(str(qr_dir / f"projekt-{p['nr']}.svg"))
    png = qrcode.make(url, box_size=20, **kwargs)
    png.save(str(qr_dir / f"projekt-{p['nr']}.png"))
    kasten = ROOT / "kasten"
    kasten.mkdir(exist_ok=True)
    (kasten / f"projekt-{p['nr']}.svg").write_text(infokasten.svg(p, url), encoding="utf-8")
    return url


def main():
    docs = ROOT / "docs"
    if docs.exists():
        shutil.rmtree(docs)
    docs.mkdir()
    (docs / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copy(ROOT / "secrets.yaml.beispiel", docs / "secrets.yaml.beispiel")

    eintraege, links, kap_eintraege = [], [], []
    for k in KAPITEL:
        ziel = docs / f"k{k['nr']}"
        ziel.mkdir()
        baue_kapitelseite(k, ziel)
        url = f"{BASE}k{k['nr']}/"
        qr_dateien(url, f"kapitel-{k['nr']}")
        (ROOT / "kasten").mkdir(exist_ok=True)
        (ROOT / "kasten" / f"kapitel-{k['nr']}.svg").write_text(infokasten.kapitel_svg(k, url), encoding="utf-8")
        links.append(f"Kapitel {k['nr']}: {url}")
        kap_eintraege.append(
            f'<li><a href="k{k["nr"]}/"><strong>Kapitel {k["nr"]}</strong> – {html.escape(k["titel"])}'
            f'<br><span class="mut">{len(k["dateien"])} Dateien</span></a></li>')
    for p in PROJEKTE:
        ziel = docs / f"p{p['nr']}"
        ziel.mkdir()
        baue_projektseite(p, ziel)
        url = baue_qr(p)
        links.append(f"Projekt {p['nr']}: {url}")
        eintraege.append(
            f'<li><a href="p{p["nr"]}/"><strong>Projekt {p["nr"]}</strong> – {html.escape(p["titel"])}'
            f'<br><span class="mut">{p["kosten"]} · {p["dauer"]} · {punkte(p["stufe"])}</span></a></li>')

    start = ("<h1>ESP32 Grundlagen und Praxisbeispiele – Code zum Buch</h1>"
             "<p>Hier findest du den vollständigen, getesteten Code aus dem Buch: die Beispiele aus den "
             "Grundlagen-Kapiteln und alle Projekte. Jede Seite hat einen Knopf zum Kopieren und zum Herunterladen.</p>"
             "<h2>Teil I – Grundlagen</h2>"
             f'<ul class="liste">{"".join(kap_eintraege)}</ul>'
             "<h2>Teil II – Projekte</h2>"
             f'<ul class="liste">{"".join(eintraege)}</ul>'
             '<p><a href="secrets.yaml.beispiel">Vorlage für secrets.yaml</a></p>')
    (docs / "index.html").write_text(seite("Übersicht", start, 0), encoding="utf-8")

    (ROOT / "qr" / "LINKS.txt").write_text("\n".join(links) + "\n", encoding="utf-8")
    print("Fertig. Basis-URL:", BASE)
    print("\n".join(links))
    if USER == "BENUTZERNAME":
        print("\nHINWEIS: github_user in tools/config.json fehlt noch – QR-Codes sind nur Platzhalter!")


if __name__ == "__main__":
    main()
