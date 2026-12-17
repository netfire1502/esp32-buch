// Taster einlesen
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 5
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

const int TASTER = 18;
const int LED = 4;

void setup() {
  pinMode(TASTER, INPUT_PULLUP);
  pinMode(LED, OUTPUT);
}

void loop() {
  bool gedrueckt = digitalRead(TASTER) == LOW;
  digitalWrite(LED, gedrueckt);
}
