// Taster entprellen
// Buch: "ESP32 Grundlagen und Praxisbeispiele", Kapitel 5
// Board: ESP32 DevKit V1 (Arduino-ESP32-Core 3.x)

const int TASTER = 18;   // Taster zwischen GPIO 18 und GND

void setup() {
  Serial.begin(115200);
  pinMode(TASTER, INPUT_PULLUP);
}

bool stabil = HIGH, zuletzt = HIGH;
unsigned long wechselZeit = 0;
int zaehler = 0;

void loop() {
  bool jetzt = digitalRead(TASTER);
  if (jetzt != zuletzt) { wechselZeit = millis(); zuletzt = jetzt; }
  if (millis() - wechselZeit > 30 && jetzt != stabil) {
    stabil = jetzt;
    if (stabil == LOW) Serial.printf("Druck Nr. %d\n", ++zaehler);
  }
}
