# Промпты для AI-фотографий

Постеры в `assets/*.svg` — временные художественные заглушки (процедурные пейзажи).
Ниже — готовые промпты, чтобы сгенерировать реальные фотографии под 4 направления.

**Общие требования ко всем кадрам**

- жанр: документальная спортивная фотография, репортаж, естественный свет;
- никакого фитнеса, зала, тренажёров, гантелей, зеркал, «фитнес-моделей»;
- без текста, логотипов, водяных знаков, без коллажей;
- человек в кадре — не крупным планом в лицо (со спины, в профиль, силуэт, средний план);
- холодная цветовая гамма: сталь, лёд, синий час + один тёплый акцент (солнце, фонарь, костёр);
- мягкое зерно, лёгкая дымка, ощущение холода и воздуха;
- формат: горизонтальный 3:2 или 16:10, длинная сторона 2000–2400 px, JPEG качество 85;
- для `me.svg` — вертикаль 4:5.

Итоговые имена файлов: `hero.jpg`, `ski.jpg`, `tri.jpg`, `bike.jpg`, `longevity.jpg`, `me.jpg`
в папке `assets/`. После генерации: `bash tools/swap_photos.sh`.

---

## 1. hero.jpg — главный экран

> Wide cinematic photograph of a cross-country skiing trail cutting through a snow-covered
> Nordic forest at blue hour just before sunrise, seen from a low angle so the track runs
> from the foreground into the distance. Deep blue-grey snow, faint pink light on the
> horizon behind a low ridge, cold mist between the trees, one distant skier in dark
> technical clothing moving away from camera, small in frame. Documentary sports
> photography, natural light, fine grain, muted steel and ice palette with a single warm
> accent on the horizon. No text, no logos, no gym, no fitness equipment.

## 2. ski.jpg — лыжные гонки

> Winter sports documentary photo: a cross-country skier in dark race suit skating uphill
> on a groomed track through a snowy spruce forest, shot from behind at medium distance,
> breath vapour in cold air, snow dust in the light, overcast morning with soft grey-blue
> light and a thin band of pale sun through the trees. Shallow depth of field, fine grain,
> cold palette, quiet and severe atmosphere. Real event feel, no logos, no text.

## 3. tri.jpg — триатлон

> Open-water swim start at dawn: a line of triathletes in dark wetsuits swimming away from
> camera in a calm lake, low sun creating a long golden path on the water, mist over the
> surface, dark tree line on the far shore. Shot from water level, long lens, cool blue
> water with warm highlights, fine grain, documentary sports photography.
> No text, no logos, no pool, no gym.

## 4. bike.jpg — велоспорт

> Road cyclist on a narrow serpentine road through autumn hills at sunset, shot from a
> distance with a long lens so the road forms an elegant curve through the frame, rider
> small in the composition, warm low sun behind the ridge, cool shadows in the valley,
> slight haze. Endurance riding, not a race bunch, no team kit logos, documentary
> photography, muted warm-and-cold contrast, fine grain. No text.

## 5. longevity.jpg — активное долголетие

> Early morning photograph of a man in his fifties running easily on a gravel path along a
> field at sunrise, seen from behind at medium distance, simple dark training clothes,
> long soft shadows, low mist over the grass, cool blue sky with a warm sun low on the
> horizon. Calm, dignified, real — not an advertising fitness shoot. Documentary
> photography, natural light, fine grain. No text, no logos, no gym.

## 6. me.jpg — карточка тренера (вертикаль 4:5)

> Portrait-orientation environmental photograph of a male endurance coach in his late
> thirties standing outdoors in a winter mountain landscape at dusk, three-quarter back
> view, dark technical jacket, arms relaxed, looking toward the ridge, warm light from a
> low sun on the snow behind him, cold blue shadows in front. Quiet, confident, no smile
> at camera, no studio lighting, no gym. Documentary photography, fine grain, muted
> palette. No text, no logos.

---

## Если нужен другой стиль

Меняйте только «фотографическую» часть промпта, сохраняя ограничения:
без зала, без фитнес-атрибутики, без текста, холодная гамма + один тёплый акцент.
