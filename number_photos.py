import os
import re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

folder = r"C:\Users\User\Documents\konkursng"

# Собираем все файлы, которые Pillow может открыть как изображение
files = []
for f in sorted(os.listdir(folder)):
    path = os.path.join(folder, f)
    if os.path.isfile(path):
        try:
            with Image.open(path) as test_img:
                test_img.verify()
            files.append(f)
        except Exception:
            pass

print(f"Найдено изображений: {len(files)}")
for f in files:
    print(f"  {f}")


def draw_rounded_badge(base_img, number):
    """Рисует аккуратный бейдж с номером в правом нижнем углу."""
    w, h = base_img.size
    overlay = Image.new("RGBA", base_img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Размер шрифта пропорционально ширине изображения
    font_size = max(80, int(w * 0.12))
    try:
        font = ImageFont.truetype("arialbd.ttf", font_size)
    except:
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()

    # Размеры текста
    bbox = draw.textbbox((0, 0), number, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    # Внутренние отступы плашки
    pad_x = int(font_size * 0.35)
    pad_y = int(font_size * 0.22)

    # Размеры плашки
    badge_w = tw + pad_x * 2
    badge_h = th + pad_y * 2
    radius = int(badge_h * 0.35)  # скругление углов

    # Отступ от края изображения
    margin = int(w * 0.035)
    bx1 = w - badge_w - margin
    by1 = h - badge_h - margin
    bx2 = bx1 + badge_w
    by2 = by1 + badge_h

    # --- Тень ---
    shadow = Image.new("RGBA", base_img.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    shadow_offset = int(font_size * 0.06)
    sdraw.rounded_rectangle(
        [bx1 + shadow_offset, by1 + shadow_offset,
         bx2 + shadow_offset, by2 + shadow_offset],
        radius=radius,
        fill=(0, 0, 0, 140)
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=int(font_size * 0.08)))
    overlay = Image.alpha_composite(overlay, shadow)

    # --- Плашка ---
    draw = ImageDraw.Draw(overlay)
    draw.rounded_rectangle(
        [bx1, by1, bx2, by2],
        radius=radius,
        fill=(20, 20, 20, 210),        # тёмный полупрозрачный фон
        outline=(255, 255, 255, 220),  # тонкая светлая обводка
        width=max(2, int(font_size * 0.025))
    )

    # --- Текст по центру плашки ---
    tx = bx1 + (badge_w - tw) // 2 - bbox[0]
    ty = by1 + (badge_h - th) // 2 - bbox[1]
    draw.text((tx, ty), number, font=font, fill=(255, 255, 255, 255))

    return Image.alpha_composite(base_img, overlay)


for filename in files:
    m = re.match(r"^\s*(\d+)", filename)
    if not m:
        print(f"Пропущено (нет номера в начале имени): {filename}")
        continue
    number = m.group(1)

    path = os.path.join(folder, filename)
    img = Image.open(path).convert("RGBA")

    result = draw_rounded_badge(img, number).convert("RGB")

    # Безопасное имя файла (убираем конечные точки/пробелы)
    base, ext = os.path.splitext(filename)
    base = base.rstrip(". ")
    safe_filename = base + ext
    safe_path = os.path.join(folder, safe_filename)

    result.save(safe_path, quality=95)
    print(f"Обработано: {filename} -> номер {number} (сохранено как {safe_filename})")

print("\nГотово.")