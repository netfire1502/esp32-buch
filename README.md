# ESP32 Grundlagen und Praxisbeispiele – Code zum Buch

Hier liegt der vollständige Code zum Buch **„ESP32 Grundlagen und Praxisbeispiele“**:
alle Beispiele aus den Grundlagen-Kapiteln (Teil I) und alle neun Projekte (Teil II).

Am bequemsten geht es über die **Webseite zum Buch**:
<https://netfire1502.github.io/esp32-buch/>

Im Buch führt ein QR-Code am Anfang jedes Kapitels und jedes Projekts direkt zur passenden Seite.
Dort hat jede Datei einen Knopf **„Code kopieren“** und **„Datei herunterladen“**.

## Teil I – Grundlagen

| Kapitel | Inhalt | Beispiele | Webseite |
| --- | --- | --- | --- |
| 4 | [Entwicklungsumgebung und erstes Blinken](grundlagen/kapitel-04) | Blink, serieller Monitor, Blinken mit `millis()` | [k4](https://netfire1502.github.io/esp32-buch/k4/) |
| 5 | [Eingänge und Ausgänge](grundlagen/kapitel-05) | Taster, Entprellen, PWM-Dimmen, ADC | [k5](https://netfire1502.github.io/esp32-buch/k5/) |
| 6 | [Sensoren](grundlagen/kapitel-06) | I²C-Scanner, BME280, Bewegungsmelder | [k6](https://netfire1502.github.io/esp32-buch/k6/) |
| 7 | [WLAN, Webserver und MQTT](grundlagen/kapitel-07) | WLAN, eigener Webserver, MQTT | [k7](https://netfire1502.github.io/esp32-buch/k7/) |
| 8 | [ESPHome und Home Assistant](grundlagen/kapitel-08) | Klimamonitor, Automation im Gerät | [k8](https://netfire1502.github.io/esp32-buch/k8/) |
| 9 | [Displays](grundlagen/kapitel-09) | OLED, OLED mit Verlauf, Farb-TFT mit Touch | [k9](https://netfire1502.github.io/esp32-buch/k9/) |
| 10 | [Strom sparen und Akkubetrieb](grundlagen/kapitel-10) | Deep Sleep mit Arduino und mit ESPHome | [k10](https://netfire1502.github.io/esp32-buch/k10/) |

Kapitel 4 bis 7 arbeiten mit der **Arduino IDE** (`.ino`), Kapitel 8 bis 10 mit **ESPHome** (`.yaml`).
Wo das Buch aus Platzgründen nur einen Ausschnitt zeigt, liegt hier die vollständige, lauffähige Fassung.

## Teil II – Projekte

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

Alle Projekte sind ESPHome-Konfigurationen. Zu Projekt 1, 6 und 7 gibt es auf der Webseite
zusätzlich einen Verdrahtungsplan.

## So benutzt du den Code

### Arduino-Sketches (Kapitel 4 bis 7 und 10)

1. Arduino IDE 2 installieren und unter **Werkzeuge → Board → Boardverwalter** das Paket
   **esp32** von Espressif (Version 3.x) installieren – Kapitel 4 zeigt es Schritt für Schritt.
2. Die `.ino`-Datei herunterladen und öffnen. Die IDE fragt, ob sie einen gleichnamigen
   Ordner anlegen soll: bestätigen.
3. Als Board **ESP32 Dev Module** wählen, den Port einstellen und **Hochladen** klicken.

Sketches mit `#include "secrets.h"` (Webserver und MQTT) brauchen die Datei `secrets.h` im
selben Ordner. Lade sie mit herunter und trage dort deine eigenen Zugangsdaten ein.
Für den BME280 brauchst du die Bibliothek **Adafruit BME280 Library**, für MQTT die
Bibliothek **PubSubClient** (beide über **Werkzeuge → Bibliotheken verwalten**).

### ESPHome-Konfigurationen (Kapitel 8 bis 10 und alle Projekte)

1. Den **ESPHome Device Builder** öffnen – entweder als Desktop-App für Windows, macOS
   und Linux ([esphome.io/install](https://esphome.io/install/)) oder als App in
   Home Assistant – und **Neues Gerät** anlegen.
2. Die Konfiguration des neuen Geräts bearbeiten, alles markieren und durch den
   kopierten Code ersetzen.
3. Unter **Secrets** deine WLAN-Daten eintragen – die Vorlage ist
   [`secrets.yaml.beispiel`](secrets.yaml.beispiel).
4. **Install** klicken. Beim ersten Mal per USB – mit der Desktop-App direkt am PC,
   sonst über [web.esphome.io](https://web.esphome.io) –, danach per WLAN.

Dateien, die mit `home-assistant-` beginnen, gehören nicht auf den ESP32,
sondern nach Home Assistant (Automationen und Helfer).

## Ordner im Überblick

| Ordner | Inhalt |
| --- | --- |
| `grundlagen/` | Code aus Teil I, ein Unterordner pro Kapitel |
| `projekte/` | ESPHome-Konfigurationen der Projekte aus Teil II |
| `schaltplan/` | Verdrahtungspläne (SVG) zu Projekt 1, 6 und 7 |
| `boards/` | Zeichnungen der Boards aus dem Buch (SVG), Übersicht im Maßstab 1:1 |
| `kasten/` | Infokästen der Kapitel und Projekte mit QR-Code (SVG, druckfertig) |
| `qr/` | QR-Codes zu allen Seiten (SVG für den Druck, PNG) und `LINKS.txt` |
| `docs/` | die Webseite zum Buch (wird automatisch erzeugt, nicht von Hand ändern) |
| `tools/` | Skripte, die Webseite, QR-Codes und Grafiken erzeugen |

## Getestet mit

- ESPHome 2026.11 – alle Konfigurationen geprüft, die Projekte vollständig kompiliert
- Arduino-ESP32-Core 3.x mit Arduino CLI – alle Sketches kompiliert für „ESP32 Dev Module“
- Home Assistant 2026.12

Neuere Versionen ändern gelegentlich Optionen. Wenn etwas nicht mehr
kompiliert, schau in die [Issues](https://github.com/netfire1502/esp32-buch/issues)
oder melde den Fehler dort – bitte mit Board, Version und Fehlermeldung.

## Für den Autor: Webseite und Grafiken neu bauen

```
python tools/build.py     # Webseite (docs/), QR-Codes (qr/) und Infokästen (kasten/)
python tools/schaltplan.py  # Verdrahtungspläne (schaltplan/)
python tools/boards.py    # Board-Zeichnungen (boards/)
```

Die Projektdaten stehen in `tools/projekte.py`, die Kapiteldaten in `tools/grundlagen.py`.
GitHub Pages veröffentlicht den Ordner `/docs` aus dem Branch `main`.
Der GitHub-Benutzername steht in `tools/config.json`.

## Lizenz

Der Code steht unter der MIT-Lizenz (siehe [LICENSE](LICENSE)) und darf frei
verwendet und verändert werden. Der Buchtext ist urheberrechtlich geschützt.
