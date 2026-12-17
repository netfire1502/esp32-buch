// Deep Sleep mit Arduino
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 10
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

#define SCHLAF_SEKUNDEN 900

RTC_DATA_ATTR int startZaehler = 0;   // überlebt den Tiefschlaf

void setup() {
  Serial.begin(115200);
  startZaehler++;
  Serial.printf("Aufgewacht, Nr. %d\n", startZaehler);
  // ... messen, per WLAN senden ...
  esp_sleep_enable_timer_wakeup((uint64_t)SCHLAF_SEKUNDEN * 1000000ULL);
  esp_deep_sleep_start();
}

void loop() {}   // wird nie erreicht
