// Parts check for the Mega Tree wiring. Flash this if something does nothing, open serial at 115200.
// Every 2 s it says whether the screen answers and whether the button is down, chirps the buzzer and
// nudges the servo. The screen shows stripes if it works. Board: ESP32 Dev Module. No libraries.
#include <Wire.h>

const int PIN_SERVO = 13, PIN_BUZZ = 25, GND_BUZZ = 33, PIN_BTN = 27, GND_BTN = 26;

static void cmd(uint8_t c) { Wire.beginTransmission(0x3C); Wire.write(0x00); Wire.write(c); Wire.endTransmission(); }
static void stripes() {
  const uint8_t init[] = {0xAE,0xD5,0x80,0xA8,0x3F,0xD3,0x00,0x40,0x8D,0x14,0x20,0x00,0xA1,0xC8,
                          0xDA,0x12,0x81,0xCF,0xD9,0xF1,0xDB,0x40,0xA4,0xA6,0xAF,0x21,0,127,0x22,0,7};
  for (uint8_t c : init) cmd(c);
  for (int i = 0; i < 1024; i++) { Wire.beginTransmission(0x3C); Wire.write(0x40); Wire.write((i / 8) % 2 ? 0xFF : 0x00); Wire.endTransmission(); }
}

void setup() {
  Serial.begin(115200);
  pinMode(GND_BTN, OUTPUT); digitalWrite(GND_BTN, LOW);
  pinMode(GND_BUZZ, OUTPUT); digitalWrite(GND_BUZZ, LOW);
  pinMode(PIN_BTN, INPUT_PULLUP);
  ledcAttachChannel(PIN_SERVO, 50, 14, 0);
  ledcAttachChannel(PIN_BUZZ, 1000, 10, 4);
  Wire.begin(21, 22, 400000);
}

void loop() {
  static bool left = false;
  Wire.beginTransmission(0x3C);
  bool screen = Wire.endTransmission() == 0;
  if (screen) stripes();
  Serial.printf("screen %s | button %s | chirp | servo %s\n", screen ? "OK" : "NOT FOUND (SDA D21, SCL D22, VCC, GND)",
                digitalRead(PIN_BTN) == LOW ? "DOWN" : "up", left ? "left" : "right");
  ledcWriteTone(PIN_BUZZ, 988); ledcWrite(PIN_BUZZ, 60); delay(120); ledcWriteTone(PIN_BUZZ, 0);
  left = !left;
  ledcWrite(PIN_SERVO, (uint32_t)(left ? 1100 : 1900) * 16384 / 20000);
  delay(1900);
}
