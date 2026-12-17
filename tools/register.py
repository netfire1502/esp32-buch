"""Stichwortverzeichnis: Begriffe -> Suchmuster. Die Seitenzahlen ermittelt satz.py aus dem PDF."""
import re

# (Eintrag im Verzeichnis, regulärer Ausdruck); Groß-/Kleinschreibung zählt
BEGRIFFE = [
    ("3,3 V", r"3,3\s?V"),
    ("ADC (Analog-Digital-Wandler)", r"\bADC"),
    ("Akku", r"Akku"),
    ("analogRead()", r"analogRead"),
    ("Arduino IDE", r"Arduino IDE"),
    ("Automation (Home Assistant)", r"Automation"),
    ("Baudrate", r"Baudrate"),
    ("BME280", r"BME280"),
    ("Bluetooth-Proxy", r"Bluetooth-Proxy"),
    ("BOOT-Taste", r"BOOT-Taste"),
    ("Bootloop", r"Bootloop"),
    ("Broker (MQTT)", r"Broker"),
    ("Brownout", r"Brownout"),
    ("CH340", r"CH340"),
    ("Cheap Yellow Display (CYD)", r"Cheap Yellow|\bCYD"),
    ("CP2102", r"CP2102"),
    ("Datenkabel (USB)", r"Datenkabel|Datenleitung"),
    ("Deep Sleep", r"Deep Sleep|deep_sleep"),
    ("delay()", r"delay\("),
    ("Desktop-App (ESPHome)", r"Desktop-App"),
    ("DevKit (ESP32 DevKit V1)", r"DevKit"),
    ("digitalRead()", r"digitalRead"),
    ("digitalWrite()", r"digitalWrite"),
    ("DS18B20", r"DS18B20"),
    ("E-Paper", r"E-Paper"),
    ("Entprellen", r"[Ee]ntprell"),
    ("ESP32-C3", r"ESP32-C3"),
    ("ESP32-C6", r"ESP32-C6"),
    ("ESP32-S3", r"ESP32-S3"),
    ("ESPHome", r"ESPHome"),
    ("Fehlersuche", r"Fehlersuche"),
    ("Flash (Speicher, flashen)", r"[Ff]lash"),
    ("GND", r"\bGND\b"),
    ("GPIO", r"\bGPIO"),
    ("Home Assistant", r"Home Assistant"),
    ("I²C", r"I²C|\bi2c"),
    ("ILI9341", r"ILI9341"),
    ("INPUT_PULLUP", r"INPUT_PULLUP"),
    ("Lambda (ESPHome)", r"[Ll]ambda"),
    ("LED", r"\bLEDs?\b"),
    ("Lesekopf (optisch)", r"Lesekopf"),
    ("LilyGO", r"LilyGO"),
    ("LiPo-Akku", r"LiPo"),
    ("Logger / Log", r"\blogger\b|\bLogs?\b"),
    ("Löten", r"[Ll]öt"),
    ("millis()", r"millis"),
    ("Mosquitto", r"Mosquitto"),
    ("MQTT", r"MQTT"),
    ("Multimeter", r"Multimeter"),
    ("Netzspannung (230 V)", r"Netzspannung|230\s?V"),
    ("OLED", r"OLED"),
    ("OTA (Update per WLAN)", r"\bOTA\b"),
    ("PIR-Bewegungsmelder", r"\bPIR\b|Bewegungsmelder"),
    ("Pull-up / Pull-down", r"Pull-up|Pull-down|Pullup"),
    ("PWM", r"\bPWM"),
    ("Relais", r"Relais"),
    ("secrets.yaml / secrets.h", r"secrets\.(yaml|h)"),
    ("Serieller Monitor", r"[Ss]eriellen? Monitor"),
    ("SML (Stromzähler-Protokoll)", r"\bSML\b"),
    ("Spannungsteiler", r"Spannungsteiler"),
    ("SPI", r"\bSPI\b"),
    ("SSD1306", r"SSD1306"),
    ("Steckbrett", r"Steckbrett"),
    ("Strapping-Pin", r"Strapping"),
    ("SuperMini (ESP32-C3)", r"SuperMini"),
    ("T-Display S3", r"T-Display"),
    ("Taster", r"Taster"),
    ("TFT-Display", r"\bTFT"),
    ("Touch", r"Touch"),
    ("Treiber (USB)", r"Treiber"),
    ("UART", r"UART"),
    ("USB-C", r"USB-C"),
    ("Vorwiderstand", r"Vorwiderstand"),
    ("Watchdog", r"Watchdog"),
    ("Waveshare", r"Waveshare"),
    ("Webserver", r"Webserver|web_server"),
    ("WLAN", r"WLAN"),
    ("XPT2046 (Touch-Controller)", r"XPT2046"),
    ("YAML", r"YAML"),
]

MAX_SEITEN = 6  # häufige Begriffe: nur die Seiten mit den meisten Treffern


def normalisieren(txt):
    txt = re.sub(r"[-\u00ad\x02\ufffe]\r?\n", "", txt)  # Silbentrennung am Zeilenende
    return re.sub(r"\s+", " ", txt)


def ermitteln(seitentexte, von, bis):
    """seitentexte: Liste (1-basiert über Index+1); nur Seiten von..bis (inklusive) zählen."""
    reg = {}
    for eintrag, muster in BEGRIFFE:
        rx = re.compile(muster)
        treffer = {}
        for nr in range(von, bis + 1):
            n = len(rx.findall(seitentexte[nr - 1]))
            if n:
                treffer[nr] = n
        if not treffer:
            continue
        seiten = sorted(treffer)
        if len(seiten) > MAX_SEITEN:
            seiten = sorted(sorted(treffer, key=lambda s: (-treffer[s], s))[:MAX_SEITEN])
        reg[eintrag] = seiten
    return reg


def bereiche(seiten):
    """[4,5,6,9] -> '4–6, 9'"""
    out, start = [], None
    for i, s in enumerate(seiten):
        if start is None:
            start = s
        if i + 1 == len(seiten) or seiten[i + 1] != s + 1:
            out.append(str(start) if start == s else f"{start}–{s}" if s - start > 1 else f"{start}, {s}")
            start = None
    return ", ".join(out)
