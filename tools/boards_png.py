"""Rendert boards/*.svg als PNG (für das Claude-Dokument) über headless Edge."""
import subprocess, tempfile, sys, time
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
ziel = Path(sys.argv[1])
for svg in sorted((ROOT / "boards").glob("*.svg")):
    html = ziel / f"{svg.stem}.html"
    html.write_text(f'<html><body style="margin:0;background:#fff"><img src="{svg.as_uri()}" style="width:1600px;display:block"></body></html>', encoding="utf-8")
    png = ziel / f"board-{svg.stem}.png"
    png.unlink(missing_ok=True)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={tempfile.mkdtemp()}", "--hide-scrollbars",
                    f"--screenshot={png}", "--window-size=1600,1500", html.as_uri()], capture_output=True, timeout=90)
    for _ in range(30):
        if png.exists():
            break
        time.sleep(1)
    time.sleep(1)
    im = Image.open(png).convert("RGB")
    # weißen Rand unten abschneiden
    px = im.load(); h = im.height
    while h > 10 and all(px[x, h - 1] == (255, 255, 255) for x in range(0, im.width, 8)):
        h -= 1
    im.crop((0, 0, im.width, h + 20)).save(png)
    print(png.name, im.width, h + 20)
