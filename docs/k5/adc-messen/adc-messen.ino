// ADC: Spannung messen
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 5
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

void setup() {
  Serial.begin(115200);
}

void loop() {
  int roh = analogRead(34);
  int mV = analogReadMilliVolts(34);   // kalibrierter Wert
  Serial.printf("roh %4d   %4d mV\n", roh, mV);
  delay(200);
}
