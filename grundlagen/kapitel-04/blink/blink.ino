// Der erste Sketch: Blink
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 4
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

const int LED_PIN = 4;

void setup() {
  pinMode(LED_PIN, OUTPUT);     // Pin als Ausgang
}

void loop() {
  digitalWrite(LED_PIN, HIGH);  // 3,3 V an
  delay(500);                   // 500 ms warten
  digitalWrite(LED_PIN, LOW);   // aus
  delay(500);
}
