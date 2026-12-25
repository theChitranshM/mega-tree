#!/usr/bin/env bash
# Puts the Mega Tree firmware on an ELEGOO ESP32 (30 pin, USB-C). Usage: ./flash.sh [port]
set -euo pipefail
cd "$(dirname "$0")/bin"

port="${1:-}"
if [ -z "$port" ]; then
  shopt -s nullglob
  ports=(/dev/cu.usbserial* /dev/cu.SLAB_USBtoUART* /dev/cu.wchusbserial* /dev/ttyUSB*)
  if [ ${#ports[@]} -eq 0 ]; then
    echo "no board found. try another usb-c cable (some only charge)."; exit 1
  elif [ ${#ports[@]} -gt 1 ]; then
    printf 'more than one port. pick one:  ./flash.sh %s\n' "${ports[0]}"; printf '  %s\n' "${ports[@]}"; exit 1
  fi
  port="${ports[0]}"
fi

venv="$HOME/.cache/mega-tree/venv"
if [ ! -x "$venv/bin/python" ] || ! "$venv/bin/python" -c 'import esptool' 2>/dev/null; then
  echo "getting the flashing tool (once)..."
  python3 -m venv "$venv"
  "$venv/bin/pip" install -q esptool
fi

echo "planting the mega tree on $port ..."
"$venv/bin/python" -m esptool --chip esp32 --port "$port" --baud 460800 write-flash \
  0x1000 bootloader.bin 0x8000 partitions.bin 0xe000 boot_app0.bin 0x10000 megatree.bin

echo
echo "merry christmas. the button mutes the jingle."
