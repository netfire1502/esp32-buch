// Mit dem WLAN verbinden
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 7
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

#include <WiFi.h>

const char* SSID = "MeinWLAN";
const char* PASS = "geheim";

void setup() {
  Serial.begin(115200);
  WiFi.mode(WIFI_STA);
  WiFi.begin(SSID, PASS);
  while (WiFi.status() != WL_CONNECTED) { delay(300); Serial.print("."); }
  Serial.printf("\nVerbunden, IP: %s, Signal: %d dBm\n",
                WiFi.localIP().toString().c_str(), WiFi.RSSI());
}
void loop() {}
