// MQTT: Nachrichten für das ganze Haus
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 7
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

#include <WiFi.h>
#include <PubSubClient.h>
#include "secrets.h"

WiFiClient net;
PubSubClient mqtt(net);

void empfangen(char* topic, byte* daten, unsigned int len) {
  String text((char*)daten, len);
  if (String(topic) == "buero/led/set") digitalWrite(4, text == "ON");
}

void verbinden() {
  while (!mqtt.connected()) {
    if (mqtt.connect("esp32-buero", MQTT_USER, MQTT_PASS)) {
      mqtt.subscribe("buero/led/set");
    } else delay(2000);
  }
}

void setup() {
  pinMode(4, OUTPUT);
  WiFi.begin(SSID, PASS);
  while (WiFi.status() != WL_CONNECTED) delay(300);
  mqtt.setServer(MQTT_HOST, 1883);
  mqtt.setCallback(empfangen);
}

unsigned long zuletzt = 0;
void loop() {
  if (!mqtt.connected()) verbinden();
  mqtt.loop();
  if (millis() - zuletzt > 10000) {
    zuletzt = millis();
    mqtt.publish("buero/laufzeit", String(millis() / 1000).c_str());
  }
}
