// Blinken ohne delay() mit millis()
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 4
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

void setup() {
  pinMode(4, OUTPUT);
}

unsigned long letzterWechsel = 0;
bool an = false;

void loop() {
  if (millis() - letzterWechsel >= 500) {
    letzterWechsel = millis();
    an = !an;
    digitalWrite(4, an);
  }
  // hier kann anderer Code ohne Wartezeit laufen
}
