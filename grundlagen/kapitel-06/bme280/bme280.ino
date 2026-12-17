// Temperatur, Feuchte und Luftdruck mit dem BME280
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 6
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

#include <Wire.h>
#include <Adafruit_BME280.h>

Adafruit_BME280 bme;

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!bme.begin(0x76)) {
    Serial.println("BME280 nicht gefunden – Adresse 0x77 probieren");
    while (true) delay(1000);
  }
}

void loop() {
  Serial.printf("%.1f °C  %.0f %%  %.0f hPa\n",
    bme.readTemperature(), bme.readHumidity(), bme.readPressure() / 100.0);
  delay(5000);
}
