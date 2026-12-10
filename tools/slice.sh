#!/bin/bash
# Нарезка длинного скриншота через sips (без сторонних библиотек).
# Использование: ./tools/slice.sh .shots/full.png 1840
set -e
SRC="$1"
STEP="${2:-1800}"
DIR="$(dirname "$SRC")"
BASE="$(basename "$SRC" .png)"
HEIGHT=$(sips -g pixelHeight "$SRC" | awk '/pixelHeight/{print $2}')
WIDTH=$(sips -g pixelWidth "$SRC" | awk '/pixelWidth/{print $2}')
N=$(( (HEIGHT + STEP - 1) / STEP ))
for ((i=0; i<N; i++)); do
  OFF=$((i*STEP))
  sips -c "$STEP" "$WIDTH" --cropOffset "$OFF" 0 "$SRC" --out "$DIR/${BASE}-$i.png" >/dev/null
  sips -Z 900 "$DIR/${BASE}-$i.png" >/dev/null
done
echo "$BASE: ${WIDTH}x${HEIGHT} -> $N частей"
