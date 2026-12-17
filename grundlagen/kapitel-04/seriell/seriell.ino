// Der serielle Monitor
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 4
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("Hallo vom ESP32!");
  Serial.printf("Chip: %s, Rev %d, %d Kerne\n",
                ESP.getChipModel(), ESP.getChipRevision(), ESP.getChipCores());
  Serial.printf("Flash: %u MB\n", ESP.getFlashChipSize() / (1024 * 1024));
}

void loop() {
  Serial.printf("Laufzeit: %lu s\n", millis() / 1000);
  delay(2000);
}
