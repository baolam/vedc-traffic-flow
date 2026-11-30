// Pin test: all OFF, then each signal pin alone. Prints GPIO4 (safe-stop) level on every change.
#include <Arduino.h>
struct P { int pin; const char* name; };
const P PINS[] = {{23,"NS_RED(23)"},{22,"NS_YELLOW(22)"},{21,"NS_GREEN(21)"},
                  {19,"EW_RED(19)"},{18,"EW_YELLOW(18)"},{5,"EW_GREEN(5)"}};
const int N = 6, STEP_MS = 4000;
int lastBtn = -1; int last16 = -1; int step = N; bool first = true; unsigned long t0 = 0;
void setup() {
  Serial.begin(115200);
  for (auto& p : PINS) { pinMode(p.pin, OUTPUT); digitalWrite(p.pin, LOW); }
  pinMode(4, INPUT_PULLUP);
  pinMode(16, INPUT_PULLUP);
}
void loop() {
  int b = digitalRead(4);
  if (b != lastBtn) { lastBtn = b; Serial.printf("BTN,%lu,GPIO4=%s\n", millis(), b ? "HIGH(nha)" : "LOW(noi GND)"); }
  int b16 = digitalRead(16);
  if (b16 != last16) { last16 = b16; Serial.printf("BTN,%lu,GPIO16=%s\n", millis(), b16 ? "HIGH(nha)" : "LOW(noi GND)"); }
  if (millis() - t0 >= STEP_MS || first) { first = false;
    t0 = millis(); step = (step + 1) % (N + 1);
    for (auto& p : PINS) digitalWrite(p.pin, LOW);
    if (step == N) Serial.printf("STEP,%lu,ALL_OFF\n", millis());
    else { digitalWrite(PINS[step].pin, HIGH); Serial.printf("STEP,%lu,ON,%s\n", millis(), PINS[step].name); }
  }
  delay(5);
}
