// Ein eigener Webserver
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 7
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

#include <WiFi.h>
#include <WebServer.h>
#include "secrets.h"

WebServer server(80);
const int LED = 4;
bool an = false;

void seite() {
  String html = "<h1>ESP32</h1><p>LED ist ";
  html += an ? "AN" : "AUS";
  html += "</p><a href='/umschalten'><button>Umschalten</button></a>";
  server.send(200, "text/html; charset=utf-8", html);
}

void umschalten() {
  an = !an;
  digitalWrite(LED, an);
  server.sendHeader("Location", "/");
  server.send(303);
}

void setup() {
  pinMode(LED, OUTPUT);
  WiFi.begin(SSID, PASS);
  while (WiFi.status() != WL_CONNECTED) delay(300);
  server.on("/", seite);
  server.on("/umschalten", umschalten);
  server.begin();
}

void loop() { server.handleClient(); }
