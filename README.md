# ESP32 Grundlagen und Praxisbeispiele – Code zum Buch

Hier liegt der vollständige Code zu allen neun Projekten aus dem Buch
**„ESP32 Grundlagen und Praxisbeispiele – Vom ersten Blinken zum eigenen Smart-Home-Display“**.

Am bequemsten geht es über die Webseite zum Buch (QR-Code im Buch scannen):
Dort hat jede Datei einen Knopf **„Code kopieren“** und **„Datei herunterladen“**.

| Nr. | Projekt | Kosten | Dauer | Schwierigkeit |
| --- | --- | --- | --- | --- |
| 0 | [Bluetooth-Proxy – nur das Board](projekte/00-bluetooth-proxy) | ca. 10 € | 30 min | ●○○○○ |
| 1 | [Wetterstation mit OLED](projekte/01-wetterstation) | ca. 35 € | 2 h | ●●○○○ |
| 2 | [Abfallkalender mit Farbdisplay](projekte/02-abfallkalender) | ca. 30 € | 2 h | ●●○○○ |
| 3 | [Touch-Statusdisplay mit dem CYD](projekte/03-touch-display) | ca. 30 € | 3 h | ●●●○○ |
| 4 | [Heizungsmonitor über MQTT](projekte/04-heizungsmonitor) | ca. 30 € | 3 h | ●●●○○ |
| 5 | [Smarte Steckdose ohne Cloud](projekte/05-steckdose) | ca. 20–25 € | 1 h | ●●●○○ |
| 6 | [E-Paper-Statusboard](projekte/06-epaper-statusboard) | ca. 50 € | 3 h | ●●●○○ |
| 7 | [Stromzähler auslesen mit Lesekopf](projekte/07-stromzaehler) | ca. 50 € | 1 h | ●●○○○ |
| 8 | [Abfahrtsanzeige mit dem T-Display S3](projekte/08-abfahrtsanzeige) | ca. 30 € | 2 h | ●●●○○ |

## So benutzt du den Code

1. In Home Assistant das ESPHome-Add-on öffnen und **Neues Gerät** anlegen.
2. Die Konfiguration des neuen Geräts bearbeiten, alles markieren und durch den
   Code aus dem Projektordner ersetzen.
3. Unter **Secrets** deine WLAN-Daten eintragen – die Vorlage ist
   [`secrets.yaml.beispiel`](secrets.yaml.beispiel).
4. **Install** klicken.

Dateien, die mit `home-assistant-` beginnen, gehören nicht auf den ESP32,
sondern nach Home Assistant (Automationen und Helfer).

## Getestet mit

- ESPHome 2026.11
- Home Assistant 2026.12

Neuere Versionen ändern gelegentlich Optionen. Wenn etwas nicht mehr
kompiliert, schau in die Issues oder melde den Fehler dort.

## Für den Autor: Webseite und QR-Codes neu bauen

```
python tools/build.py
```

erzeugt `docs/` (GitHub Pages, Quelle: Branch `main`, Ordner `/docs`) und
`qr/` (QR-Codes als SVG für den Druck und PNG). Der GitHub-Benutzername steht
in `tools/config.json`.

## Lizenz

Der Code steht unter der MIT-Lizenz (siehe [LICENSE](LICENSE)) und darf frei
verwendet und verändert werden. Der Buchtext ist urheberrechtlich geschützt.
