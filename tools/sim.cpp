// Draws the screen on a computer with the firmware's own scene.h, one PBM per frame, into argv[1].
#include <stdio.h>
#include "../firmware/megatree/scene.h"
int main(int argc, char **argv) {
  sceneInit();
  for (uint32_t f = 0; f < 200; f++) {
    drawScene(f);
    if (f < 40) continue;
    char path[512]; snprintf(path, sizeof path, "%s/f%03u.pbm", argv[1], f - 40);
    FILE *o = fopen(path, "w"); fprintf(o, "P1\n128 64\n");
    for (int y = 0; y < 64; y++) { for (int x = 0; x < 128; x++) fputs(fb[x + (y / 8) * 128] >> (y & 7) & 1 ? "1 " : "0 ", o); fputc('\n', o); }
    fclose(o);
  }
}
