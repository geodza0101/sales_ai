#!/usr/bin/env python3
"""
Карусель «Джарвис · Отчёт за 14 дней» для Instagram-ленты.
10 слайдов в кибер-стилистике на твоих фото с тёмной плашкой и оранжевой чертой.
Формат 1080x1350 (4:5).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HOME = Path.home()
PHOTOS_DIR = HOME / "Desktop/фото"
OUT_DIR = HOME / "Workspace/Content/images/jarvis_report_2w"

W, H = 1080, 1350
FONT_IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

ORANGE = (255, 140, 60)
CYAN = (120, 220, 240)
WHITE = (255, 255, 255)
GREEN = (141, 240, 204)
CREAM = (245, 238, 224)

# (photo, title, body_lines, accent_color)
SLIDES = [
    (
        "2026-04-17 20.00.59.jpg",
        "[ДЖАРВИС · ОТЧЁТ]",
        [
            "Босс, период 12-26 апреля.",
            "За 14 дней.",
            "",
            "14 продуктов · 6 ботов",
            "3 лендинга · 43 агента",
            "13 видео аватара",
            "8+ контрактов",
        ],
        CYAN,
    ),
    (
        "2026-04-17 20.02.06.jpg",
        "ОТДЕЛ ПРОДАЖ",
        [
            "2 426 сообщений",
            "1 223 от клиентов",
            "512 уникальных лидов",
            "",
            "221 сделка автоматом",
            "Конверсия 43 %",
            "Uptime 98.4 %",
        ],
        ORANGE,
    ),
    (
        "2026-04-17 20.01.17.jpg",
        "ОТДЕЛ МЕДИА",
        [
            "Просмотры · 417 834",
            "Охват · 220 992",
            "Подписчики · 7 487",
            "",
            "Reels — 95.7 % трафика",
            "Топ-видео · 218 000",
        ],
        CYAN,
    ),
    (
        "2026-04-17 20.00.54.jpg",
        "3 ШКОЛЫ ЗА 14 ДНЕЙ",
        [
            "Параллельно.",
            "Без копирайтера.",
            "Без дизайнера.",
            "",
            "Программа в 31 модуль —",
            "написана нейросетью.",
        ],
        ORANGE,
    ),
    (
        "2026-04-17 20.01.09.jpg",
        "КОНТЕНТ-ЗАВОД",
        [
            "13 видео с аватаром",
            "12 voice-файлов прогрева",
            "4 видео автомонтажа AE",
            "",
            "Production-цикл —",
            "25 минут на ролик.",
        ],
        CYAN,
    ),
    (
        "2026-04-17 20.01.44.jpg",
        "DEPLOY-ОТДЕЛ",
        [
            "Воронка с нуля — 4 часа",
            "Следующая — 40 минут",
            "",
            "43 статьи в Telegraph",
            "12 Python/Bash скриптов",
            "Это deploy-pipeline.",
        ],
        ORANGE,
    ),
    (
        "2026-04-17 20.02.17.jpg",
        "ЮРИДИЧЕСКИЙ ОТДЕЛ",
        [
            "8+ контрактов под подпись",
            "Типовые шаблоны",
            "Генератор PDF на Python",
            "",
            "Новый клиент пришёл —",
            "договор готов за 60 сек.",
        ],
        CYAN,
    ),
    (
        "2026-04-17 20.01.23.jpg",
        "AI-КОМАНДА",
        [
            "43 агента в команде",
            "37 перезапущено",
            "",
            "Маркетинг · Продажи",
            "Контент · Разработка",
            "Дизайн · Управление",
        ],
        GREEN,
    ),
    (
        "2026-04-17 20.02.33.jpg",
        "AUDIT · 14 ДНЕЙ",
        [
            "🟢 Контент · 417k",
            "🟢 14 продуктов",
            "🟢 43 агента",
            "🟢 221 сделка автомат",
            "🟢 3 школы",
            "🟢 8+ договоров",
            "",
            "Идёт в рост.",
        ],
        GREEN,
    ),
    (
        "2026-04-17 20.02.43.jpg",
        "ХОЧЕШЬ ТАКУЮ ЖЕ?",
        [
            "Два пути:",
            "",
            "Мини-курс · 4 900 ₽",
            "ai-infrastructura.ru",
            "",
            "17 поток · 49 000 ₽",
            "до 20 мая",
            "aiengineer-17.ru",
            "",
            "Ссылка в шапке профиля ↑",
        ],
        ORANGE,
    ),
]


def prep_photo(src: Path) -> Image.Image:
    img = Image.open(src).convert("RGB")
    src_ratio = img.width / img.height
    target_ratio = W / H
    if src_ratio > target_ratio:
        new_w = int(img.height * target_ratio)
        left = (img.width - new_w) // 2
        img = img.crop((left, 0, left + new_w, img.height))
    else:
        new_h = int(img.width / target_ratio)
        top = 0  # focus on face area
        img = img.crop((0, top, img.width, top + new_h))
    return img.resize((W, H), Image.LANCZOS)


def draw_panel(img: Image.Image, title: str, body_lines: list[str], accent: tuple) -> Image.Image:
    body_max_chars = max((len(l) for l in body_lines if l), default=0)
    body_size = 44 if body_max_chars <= 26 else 36 if body_max_chars <= 36 else 30
    title_size = 56

    body_font = ImageFont.truetype(FONT_BOLD, body_size)
    title_font = ImageFont.truetype(FONT_IMPACT, title_size)

    body_ascent, body_descent = body_font.getmetrics()
    body_line_h = body_ascent + body_descent + 12

    title_ascent, title_descent = title_font.getmetrics()
    title_h = title_ascent + title_descent

    pad_top = 60
    pad_bottom = 90
    accent_h = 5
    gap_after_title = 32
    gap_after_accent = 30

    text_block_h = (
        pad_top + title_h + gap_after_title + accent_h + gap_after_accent
        + body_line_h * len(body_lines) + pad_bottom
    )
    text_block_h = min(text_block_h, int(H * 0.70))
    panel_top = H - text_block_h

    # Overlay: gradient fade + solid panel
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    fade_height = 200
    fade_start = max(0, panel_top - fade_height)
    for y in range(fade_start, panel_top):
        a = int(235 * ((y - fade_start) / fade_height) ** 1.5)
        od.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    od.rectangle([(0, panel_top), (W, H)], fill=(0, 0, 0, 240))

    # Slight darken on top
    top_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(top_overlay)
    for y in range(0, 180):
        a = int(110 * (1 - y / 180))
        td.line([(0, y), (W, y)], fill=(0, 0, 0, a))

    img_rgba = img.convert("RGBA")
    img_rgba = Image.alpha_composite(img_rgba, overlay)
    img_rgba = Image.alpha_composite(img_rgba, top_overlay)
    composed = img_rgba.convert("RGB")

    draw = ImageDraw.Draw(composed)
    y = panel_top + pad_top

    # Title
    t_w = title_font.getlength(title)
    draw.text(((W - t_w) / 2, y), title, font=title_font, fill=CREAM)
    y += title_h + gap_after_title

    # Accent line
    line_w = 140
    draw.rectangle(
        [((W - line_w) / 2, y), ((W + line_w) / 2, y + accent_h)],
        fill=accent,
    )
    y += accent_h + gap_after_accent

    # Body
    for line in body_lines:
        if not line:
            y += int(body_line_h * 0.5)
            continue
        w = body_font.getlength(line)
        draw.text(((W - w) / 2, y), line, font=body_font, fill=WHITE)
        y += body_line_h

    # Footer marker (small dot · cyber)
    footer_font = ImageFont.truetype(FONT_BOLD, 22)
    footer = "▰▱▰▱  ДЖАРВИС · 14 ДНЕЙ"
    fw = footer_font.getlength(footer)
    draw.text(((W - fw) / 2, H - 36), footer, font=footer_font, fill=(180, 180, 180))

    return composed


def render(idx: int, photo: str, title: str, body: list[str], accent: tuple):
    src = PHOTOS_DIR / photo
    img = prep_photo(src)
    img = draw_panel(img, title, body, accent)
    out = OUT_DIR / f"{idx:02d}_jarvis.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG", optimize=True)
    return out


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for f in OUT_DIR.glob("*.png"):
        f.unlink()
    print(f"Rendering {len(SLIDES)} slides → {OUT_DIR}")
    for i, (photo, title, body, accent) in enumerate(SLIDES, 1):
        out = render(i, photo, title, body, accent)
        kb = out.stat().st_size // 1024
        print(f"  ✅ {i:02d}: {title:<30} ({kb} KB)")
    print(f"\n✅ Done")
