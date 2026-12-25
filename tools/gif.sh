#!/bin/sh
# Redraw media/screen.gif from the firmware's drawing code. Needs a C++ compiler and ffmpeg.
set -e
cd "$(dirname "$0")/.."
t=$(mktemp -d)
c++ -std=c++17 -O1 -o "$t/sim" tools/sim.cpp
"$t/sim" "$t"
# PBM 1 means black, the OLED's 1 means lit: negate, then scale up with hard edges
ffmpeg -loglevel error -y -framerate 20 -i "$t/f%03d.pbm" -vf "format=gray,negate,scale=512:256:flags=neighbor,pad=528:272:8:8:black" -loop 0 media/screen.gif
rm -rf "$t"
