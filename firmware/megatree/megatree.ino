// Gift 5/5, the series finale: the Mega Tree. Snow on a 0.96" OLED, Jingle Bells, a star that turns.
// Board: ELEGOO ESP32-WROOM-32, 30 pin, USB-C. Arduino FQBN esp32:esp32:esp32 (core 3.3.12). No libraries.
//
//   OLED SSD1306   VCC 3V3, GND, SCL D22, SDA D21
//   SG90 servo     orange D13, red VIN (5V), brown GND
//   passive buzzer S D25, - D33
//   KY-004 button  S D27, - D26 (middle pin stays empty)
//
// D26 and D33 are held low and used as grounds, so no breadboard is needed: the button draws almost
// nothing, and the buzzer returns through D33 the same small current D25 sends it.
// Button (or the board's BOOT): jingle off / on. The star always turns.
#include <Wire.h>
#include "scene.h"

const int PIN_SERVO = 13, PIN_BUZZ = 25, PIN_BTN = 27, PIN_BOOT = 0;
const int GND_BTN = 26, GND_BUZZ = 33;   // grounds for the button and buzzer
const int VOLUME = 30;                    // duty out of 1023. Lower is quieter; 512 is full.
const int SWEEP_LO = 700, SWEEP_HI = 2300; // servo pulse in microseconds
const int SWEEP_STEP = 6;                 // per 25 ms: about 7 s from one end to the other

static void cmd(uint8_t c) { Wire.beginTransmission(0x3C); Wire.write(0x00); Wire.write(c); Wire.endTransmission(); }
static bool oledBegin() {
  Wire.begin(21, 22, 400000);
  Wire.beginTransmission(0x3C);
  if (Wire.endTransmission() != 0) return false;
  const uint8_t init[] = {0xAE,0xD5,0x80,0xA8,0x3F,0xD3,0x00,0x40,0x8D,0x14,0x20,0x00,0xA1,0xC8,
                          0xDA,0x12,0x81,0xCF,0xD9,0xF1,0xDB,0x40,0xA4,0xA6,0xAF};
  for (uint8_t c : init) cmd(c);
  return true;
}
static void oledShow() {
  cmd(0x21); cmd(0); cmd(127); cmd(0x22); cmd(0); cmd(7);
  for (int i = 0; i < 1024; i += 16) {
    Wire.beginTransmission(0x3C); Wire.write(0x40); Wire.write(fb + i, 16); Wire.endTransmission();
  }
}

// Jingle Bells (1857, public domain). {Hz, eighths}; 0 Hz is a rest.
#define C5 523
#define D5 587
#define E5 659
#define F5 698
#define G5 784
const uint16_t TUNE[][2] = {
  {E5,2},{E5,2},{E5,4}, {E5,2},{E5,2},{E5,4}, {E5,2},{G5,2},{C5,3},{D5,1}, {E5,8},
  {F5,2},{F5,2},{F5,3},{F5,1}, {F5,2},{E5,2},{E5,2},{E5,1},{E5,1}, {E5,2},{D5,2},{D5,2},{E5,2}, {D5,4},{G5,4},
  {E5,2},{E5,2},{E5,4}, {E5,2},{E5,2},{E5,4}, {E5,2},{G5,2},{C5,3},{D5,1}, {E5,8},
  {F5,2},{F5,2},{F5,3},{F5,1}, {F5,2},{E5,2},{E5,2},{E5,1},{E5,1}, {G5,2},{G5,2},{F5,2},{D5,2}, {C5,8}, {0,12},
};
const int NOTES = sizeof TUNE / sizeof TUNE[0];
const uint32_t EIGHTH_MS = 150;

bool jingle = true, oled = false;
int note = -1, pulse = 1500, dir = SWEEP_STEP;
uint32_t noteAt = 0, noteLen = 0, servoAt = 0, frameAt = 0, frame = 0;

static void tone_(uint16_t hz) {
  ledcWriteTone(PIN_BUZZ, hz);
  if (hz) ledcWrite(PIN_BUZZ, VOLUME);
}
static void music(uint32_t now) {
  if (!jingle) return;
  if (now - noteAt >= noteLen) {
    note = (note + 1) % NOTES;
    noteAt = now; noteLen = TUNE[note][1] * EIGHTH_MS;
    tone_(TUNE[note][0]);
  } else if (now - noteAt >= noteLen - 30) tone_(0);   // gap, so repeated notes are heard
}
static void star(uint32_t now) {
  if (now - servoAt < 25) return;
  servoAt = now;
  pulse += dir;
  if (pulse >= SWEEP_HI || pulse <= SWEEP_LO) dir = -dir;
  ledcWrite(PIN_SERVO, (uint32_t)pulse * 16384 / 20000);
}
static void button(uint32_t now) {
  static bool was = false; static uint32_t at = 0;
  bool down = digitalRead(PIN_BTN) == LOW || digitalRead(PIN_BOOT) == LOW;
  if (down == was || now - at < 40) return;
  was = down; at = now;
  if (!down) return;
  jingle = !jingle;
  if (!jingle) tone_(0);
  else { note = -1; noteLen = 0; }
  Serial.println(jingle ? "jingle on" : "jingle off");
}

void setup() {
  Serial.begin(115200);
  pinMode(GND_BTN, OUTPUT); digitalWrite(GND_BTN, LOW);
  pinMode(GND_BUZZ, OUTPUT); digitalWrite(GND_BUZZ, LOW);
  pinMode(PIN_BTN, INPUT_PULLUP);
  pinMode(PIN_BOOT, INPUT_PULLUP);
  // different channels on different timers: the tune must not change the servo's 50 Hz
  ledcAttachChannel(PIN_SERVO, 50, 14, 0);
  ledcAttachChannel(PIN_BUZZ, 1000, 10, 4);
  sceneInit();
  oled = oledBegin();
  Serial.println(oled ? "mega tree: oled ok" : "mega tree: no oled at 0x3C (check SDA D21, SCL D22)");
}

void loop() {
  uint32_t now = millis();
  button(now);
  music(now);
  star(now);
  if (oled && now - frameAt >= 50) { frameAt = now; drawScene(frame++); oledShow(); }
}
