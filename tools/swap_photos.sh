#!/usr/bin/env bash
# Подменяет SVG-заглушки на готовые AI-фотографии (assets/*.jpg).
# Запуск из корня проекта:  bash tools/swap_photos.sh
set -euo pipefail

cd "$(dirname "$0")/.."

names=(hero ski tri bike longevity me)
missing=()

for n in "${names[@]}"; do
  [ -f "assets/$n.jpg" ] || missing+=("$n.jpg")
done

if [ ${#missing[@]} -gt 0 ]; then
  echo "Нет файлов: ${missing[*]}"
  echo "Положите фотографии в assets/ (см. photos/PROMPTS.md) и запустите снова."
  exit 1
fi

for n in "${names[@]}"; do
  perl -0pi -e "s{assets/$n\.svg}{assets/$n.jpg}g" index.html
done

echo "Готово: index.html теперь ссылается на assets/*.jpg"
