// PWM: Helligkeit dimmen
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 5
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

const int LED = 4;

void setup() {
  ledcAttach(LED, 5000, 8);   // 5 kHz, 8 Bit = Werte 0..255
}

void loop() {
  for (int h = 0; h <= 255; h++) { ledcWrite(LED, h); delay(4); }
  for (int h = 255; h >= 0; h--) { ledcWrite(LED, h); delay(4); }
}
