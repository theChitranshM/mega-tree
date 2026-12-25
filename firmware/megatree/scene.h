// The 128x64 picture. Plain C++ so sim/ can draw the same frames on the Mac.
#pragma once
#include <stdint.h>
#include <string.h>
#include "font5x7.h"

static uint8_t fb[1024];   // SSD1306 layout: 8 pages of 128 columns

static inline void px(int x, int y, bool on = true) {
  if (x < 0 || x > 127 || y < 0 || y > 63) return;
  if (on) fb[x + (y / 8) * 128] |= 1 << (y & 7);
  else    fb[x + (y / 8) * 128] &= ~(1 << (y & 7));
}
static void text(int x, int y, const char *s, int k = 1) {
  for (; *s; s++, x += 6 * k)
    for (int c = 0; c < 5; c++)
      for (int r = 0; r < 8; r++)
        if (FONT5X7[(*s - 32) * 5 + c] & (1 << r))
          for (int i = 0; i < k * k; i++) px(x + c * k + i % k, y + r * k + i / k);
}

struct Flake { int16_t x, y; uint8_t speed; };
static Flake flakes[40];
static uint32_t rng = 2512;
static inline int rnd(int n) { rng = rng * 1103515245u + 12345u; return (rng >> 16) % n; }

static void sceneInit() {
  for (auto &f : flakes) f = { (int16_t)rnd(128), (int16_t)rnd(64), (uint8_t)(1 + rnd(3)) };
}

static void tier(int top, int bottom, int half) {
  for (int y = top; y <= bottom; y++) {
    int w = 1 + (half - 1) * (y - top) / (bottom - top);
    for (int x = 64 - w; x <= 64 + w; x++) px(x, y);
  }
}
static void present(int x, int w, int h) {
  for (int i = 0; i < w; i++) for (int j = 0; j < h; j++) px(x + i, 61 - j);
  for (int j = 0; j < h; j++) px(x + w / 2, 61 - j, false);       // ribbon
  for (int i = 0; i < w; i++) px(x + i, 61 - h / 2, false);
  px(x + w / 2 - 2, 61 - h); px(x + w / 2 + 2, 61 - h);            // bow
  px(x + w / 2 - 1, 62 - h); px(x + w / 2 + 1, 62 - h);
}

// frame counts up about 20 a second. The first 4 seconds are the greeting.
static void drawScene(uint32_t frame) {
  memset(fb, 0, sizeof fb);
  for (auto &f : flakes) {
    if ((frame % (4 - f.speed)) == 0) { f.y++; f.x += rnd(3) - 1; }
    if (f.y > 61) { f.y = 0; f.x = rnd(128); }
  }
  if (frame < 80) {
    text(31, 14, "MERRY");                   // centred, 2x below
    text(10, 26, "CHRISTMAS", 2);
    text(40, 48, "GIFT 5/5");
  } else {
    tier(12, 27, 14); tier(21, 40, 21); tier(33, 54, 29);
    for (int y = 55; y <= 61; y++) for (int x = 60; x <= 68; x++) px(x, y);   // trunk
    // star: a plus that twinkles
    int r = (frame / 6) % 2 ? 6 : 4;
    for (int i = -r; i <= r; i++) { px(64 + i, 7); px(64, 7 + i); }
    for (int i = -2; i <= 2; i++) { px(64 + i, 7 + i); px(64 + i, 7 - i); }
    // baubles: dark holes in the green that take turns
    static const int8_t b[][2] = {{60,20},{68,25},{57,31},{70,34},{62,38},{50,45},{76,46},{64,49},{42,52},{85,52},{57,52},{71,41}};
    for (int i = 0; i < 12; i++)
      if ((i + frame / 8) % 3) for (int dx = 0; dx < 3; dx++) for (int dy = 0; dy < 3; dy++)
        if (dx == 1 || dy == 1) px(b[i][0] + dx - 1, b[i][1] + dy - 1, false);
    present(20, 12, 9); present(35, 9, 7); present(87, 10, 11); present(100, 13, 7);
  }
  for (int x = 0; x < 128; x++) { px(x, 63); if ((x * 7 % 23) < 9) px(x, 62); }   // snow on the ground
  for (auto &f : flakes) { px(f.x, f.y); if (f.speed == 3) { px(f.x + 1, f.y); px(f.x, f.y + 1); } }
  if (frame >= 80) {                           // the label sits on a clear patch, over the snow
    for (int y = 0; y < 21; y++) for (int x = 0; x < 27; x++) px(x, y, false);
    text(1, 2, "GIFT"); text(1, 12, "5/5");
  }
}
