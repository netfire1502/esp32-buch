"""Stammdaten für den Code aus Teil I (Grundlagen) – Quelle für Webseite, QR-Codes und Buchkästen.

Pfade sind relativ zum Ordner grundlagen/. Arduino-Sketches liegen jeweils in einem
eigenen Ordner mit gleichem Namen, so wie die Arduino IDE es erwartet.
"""

KAPITEL = [
    dict(nr=4, ordner="kapitel-04", titel="Entwicklungsumgebung und erstes Blinken", dateien=[
        ("blink/blink.ino", "Der erste Sketch: LED an GPIO 4 blinkt"),
        ("seriell/seriell.ino", "Ausgaben im seriellen Monitor"),
        ("millis-blink/millis-blink.ino", "Blinken ohne delay() mit millis()"),
    ]),
    dict(nr=5, ordner="kapitel-05", titel="Eingänge und Ausgänge", dateien=[
        ("taster/taster.ino", "Taster einlesen"),
        ("entprellen/entprellen.ino", "Taster entprellen und Drücke zählen"),
        ("pwm-dimmen/pwm-dimmen.ino", "LED per PWM dimmen"),
        ("adc-messen/adc-messen.ino", "Spannung mit dem ADC messen"),
    ]),
    dict(nr=6, ordner="kapitel-06", titel="Sensoren", dateien=[
        ("i2c-scanner/i2c-scanner.ino", "I²C-Scanner: Adressen am Bus finden"),
        ("bme280/bme280.ino", "Temperatur, Feuchte und Luftdruck (BME280)"),
        ("bewegungsmelder/bewegungsmelder.ino", "Bewegungsmelder schaltet LED"),
    ]),
    dict(nr=7, ordner="kapitel-07", titel="WLAN, Webserver und MQTT", dateien=[
        ("wlan/wlan.ino", "Mit dem WLAN verbinden"),
        ("webserver/webserver.ino", "Eigener Webserver mit Schaltknopf"),
        ("webserver/secrets.h", "Zugangsdaten für den Webserver"),
        ("mqtt/mqtt.ino", "MQTT: LED schalten und Laufzeit senden"),
        ("mqtt/secrets.h", "Zugangsdaten für WLAN und MQTT"),
    ]),
    dict(nr=8, ordner="kapitel-08", titel="ESPHome und Home Assistant", dateien=[
        ("klima-buero.yaml", "Die erste Konfiguration: Klimamonitor"),
        ("klima-buero-automation.yaml", "Mit Automation: LED bei hoher Luftfeuchte"),
    ]),
    dict(nr=9, ordner="kapitel-09", titel="Displays", dateien=[
        ("klima-oled.yaml", "Klimamonitor mit OLED"),
        ("klima-oled-verlauf.yaml", "Versuch: Verlaufsanzeige auf dem OLED"),
        ("tft-touch.yaml", "Farb-TFT mit Touch (ILI9341 und XPT2046)"),
    ]),
    dict(nr=10, ordner="kapitel-10", titel="Strom sparen und Akkubetrieb", dateien=[
        ("deep-sleep/deep-sleep.ino", "Deep Sleep mit Arduino"),
        ("klima-deep-sleep.yaml", "Deep Sleep mit ESPHome und Wartungsschalter"),
    ]),
]
