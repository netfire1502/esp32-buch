// Bewegungsmelder auswerten
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 6
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

void setup() { pinMode(27, INPUT); pinMode(4, OUTPUT); }
void loop()  { digitalWrite(4, digitalRead(27)); }
