#!/usr/bin/env sh
# Build and copy the firmware the browser installer serves.
# Run after changing anything under src/, then commit docs/firmware/ - and,
# if it was found, the copy in the Hackerwerkstatt repo, which is where the
# flasher is actually served from (hackerwerkstatt.de).
set -eu
cd "$(dirname "$0")/.."
pio run
cp .pio/build/esp32-c6-devkitc-1/firmware.factory.bin docs/firmware/mf26-standalone.bin
echo "docs/firmware/mf26-standalone.bin aktualisiert ($(du -h docs/firmware/mf26-standalone.bin | cut -f1))"

HW=../Hackerwerkstatt/Workshops/02-05-Firmware/flasher
if [ -d "$HW" ]; then
  cp docs/firmware/mf26-standalone.bin "$HW/firmware/mf26-standalone.bin"
  cp docs/manifest.json "$HW/manifest.json"
  echo "Kopie in $HW aktualisiert - dort committen und pushen."
else
  echo "Hinweis: $HW nicht gefunden, die Flasher-Seite auf hackerwerkstatt.de bleibt alt."
fi
