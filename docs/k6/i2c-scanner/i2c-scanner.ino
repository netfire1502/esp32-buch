// Der I²C-Scanner
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 6
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  for (byte a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) Serial.printf("Gefunden: 0x%02X\n", a);
  }
}
void loop() {}
