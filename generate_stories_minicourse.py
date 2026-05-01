#!/usr/bin/env python3
"""
Генератор серии Instagram Stories для прогрева мини-курса ai-infrastructura.ru
Стиль: тёмный фон, белый текст, акцентные цвета, tech-эстетика.
Формат: 1080x1920 (9:16)
"""

from pathlib import Path
from textwrap import wrap
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path.home() / "Workspace/Content/images/stories_minicourse"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920

# Цвета
BG_BLACK = (13, 13, 13)
BG_DARK_BLUE = (10, 22, 40)
WHITE = (255, 255, 255)
GRAY = (136, 136, 136)
LIGHT_GRAY = (180, 180, 180)
ORANGE = (255, 149, 0)
CYAN = (0, 210, 255)
PURPLE = (160, 100, 255)
GREEN = (0, 220, 100)
DIM_WHITE = (200, 200, 200)

# Шрифты macOS
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def gradient_bg(draw, w, h, color_top, color_bot):
    """Вертикальный градиент."""
    for y in range(h):
        r = int(color_top[0] + (color_bot[0] - color_top[0]) * y / h)
        g = int(color_top[1] + (color_bot[1] - color_top[1]) * y / h)
        b = int(color_top[2] + (color_bot[2] - color_top[2]) * y / h)
        draw.line([(0, y), (w, y)], fill=(r, g, b))


def draw_accent_line(draw, x, y1, y2, color, width=3):
    """Вертикальная акцентная линия."""
    draw.line([(x, y1), (x, y2)], fill=color, width=width)


def draw_centered_text(draw, text, y, fnt, fill=WHITE, line_spacing=10):
    """Рисует многострочный текст по центру."""
    lines = text.split("\n")
    current_y = y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=fnt)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (W - tw) // 2
        draw.text((x, current_y), line, font=fnt, fill=fill)
        current_y += th + line_spacing
    return current_y


def draw_left_text(draw, text, x, y, fnt, fill=WHITE, line_spacing=8, max_width=None):
    """Рисует текст с левым выравниванием, с переносом."""
    if max_width:
        # Примерный перенос
        char_w = draw.textbbox((0, 0), "A", font=fnt)[2]
        chars_per_line = max(1, max_width // max(char_w, 1))
        lines = []
        for paragraph in text.split("\n"):
            if paragraph == "":
                lines.append("")
            else:
                lines.extend(wrap(paragraph, width=chars_per_line))
    else:
        lines = text.split("\n")

    current_y = y
    for line in lines:
        draw.text((x, current_y), line, font=fnt, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=fnt)
        th = bbox[3] - bbox[1]
        current_y += th + line_spacing
    return current_y


# ===== СТОРИС 1: ХУК =====
def story_1():
    img = Image.new("RGB", (W, H), BG_BLACK)
    draw = ImageDraw.Draw(img)
    gradient_bg(draw, W, H, (13, 13, 18), (8, 15, 30))

    # Верхний маленький текст
    f_small = font(FONT_REG, 28)
    draw.text((80, 200), "3 месяца назад", font=f_small, fill=GRAY)

    # Главный текст
    f_big = font(FONT_BOLD, 72)
    y = 300
    y = draw_centered_text(draw, "MCP", y, f_big, fill=ORANGE)

    f_med = font(FONT_BOLD, 44)
    y += 20
    y = draw_centered_text(draw, "звучало как заклинание\nиз фильма про хакеров", y, f_med, fill=WHITE)

    # Разделитель
    y += 60
    draw.line([(W // 2 - 100, y), (W // 2 + 100, y)], fill=ORANGE, width=2)
    y += 60

    # Нижний текст
    f_body = font(FONT_REG, 38)
    y = draw_centered_text(draw, "Сегодня это кнопка\n«по умолчанию»\nв Claude Code", y, f_body, fill=LIGHT_GRAY)

    y += 80
    f_bottom = font(FONT_BOLD, 36)
    draw_centered_text(draw, "Терминология пугает.\nРеальность — проще.", y, f_bottom, fill=WHITE)

    # Свайп
    f_swipe = font(FONT_REG, 26)
    draw_centered_text(draw, "→", H - 120, f_swipe, fill=GRAY)

    img.save(OUT_DIR / "01_hook.png")
    print("✅ Story 1: Hook")


# ===== СТОРИС 2: ПАТТЕРН =====
def story_2():
    img = Image.new("RGB", (W, H), BG_BLACK)
    draw = ImageDraw.Draw(img)
    gradient_bg(draw, W, H, (10, 10, 20), (5, 12, 28))

    f_title = font(FONT_BOLD, 40)
    draw.text((80, 180), "ПАТТЕРН", font=f_title, fill=ORANGE)

    # Вертикальная акцентная линия
    draw_accent_line(draw, 60, 260, 1100, ORANGE)

    f_year = font(FONT_BOLD, 52)
    f_term = font(FONT_BOLD, 38)
    f_now = font(FONT_REG, 30)

    items = [
        ("2023", "«Что за промпт-инжиниринг?!»", "Сейчас: любой школьник умеет"),
        ("2024", "«Что за API? Токены?!»", "Сейчас: встроено в каждый сервис"),
        ("2025", "«Что за MCP?! Агенты?!»", "Сейчас: настройка по умолчанию"),
        ("2026", "«Что за оркестратор?!»", "Через полгода: кнопка в интерфейсе"),
    ]

    y = 300
    for year, term, now in items:
        draw.text((90, y), year, font=f_year, fill=ORANGE)
        draw.text((90, y + 60), term, font=f_term, fill=WHITE)
        draw.text((90, y + 110), now, font=f_now, fill=GRAY)
        y += 200

    # Вывод
    y += 40
    f_conclusion = font(FONT_BOLD, 40)
    draw_centered_text(draw, "Важно не выучить термин.\nВажно — начать.", y, f_conclusion, fill=WHITE)

    img.save(OUT_DIR / "02_pattern.png")
    print("✅ Story 2: Pattern")


# ===== СТОРИС 3: ОТМАЗКА =====
def story_3():
    img = Image.new("RGB", (W, H), BG_BLACK)
    draw = ImageDraw.Draw(img)
    gradient_bg(draw, W, H, (18, 8, 8), (10, 5, 15))

    f_small = font(FONT_REG, 28)
    draw.text((80, 200), "Популярная отмазка:", font=f_small, fill=GRAY)

    # Цитата в кавычках
    f_quote_mark = font(FONT_BOLD, 120)
    draw.text((60, 280), "«", font=f_quote_mark, fill=(60, 60, 60))

    f_quote = font(FONT_REG, 38)
    quote_text = "Я творческий человек.\nТехничка — не моё.\nНайду вайбкодера,\nбуду идеи накидывать"
    draw_left_text(draw, quote_text, 100, 420, f_quote, fill=LIGHT_GRAY)

    draw.text((880, 620), "»", font=f_quote_mark, fill=(60, 60, 60))

    # Разделитель
    y = 780
    draw.line([(W // 2 - 100, y), (W // 2 + 100, y)], fill=(80, 30, 30), width=2)
    y += 60

    # Ответ
    f_answer = font(FONT_BOLD, 56)
    draw_centered_text(draw, "Нет.", y, f_answer, fill=ORANGE)
    y += 90

    f_body = font(FONT_REG, 36)
    body = "Он пойдёт к ИИ\nи перековеркает всё\nчерез своё восприятие.\n\nОт твоей идеи\nостанется название."
    draw_centered_text(draw, body, y, f_body, fill=WHITE)

    img.save(OUT_DIR / "03_excuse.png")
    print("✅ Story 3: Excuse")


# ===== СТОРИС 4: СУТЬ =====
def story_4():
    img = Image.new("RGB", (W, H), BG_BLACK)
    draw = ImageDraw.Draw(img)
    gradient_bg(draw, W, H, (5, 15, 25), (8, 8, 18))

    f_title = font(FONT_BOLD, 38)
    draw.text((80, 180), "МНОГОАГЕНТНАЯ СИСТЕМА", font=f_title, fill=CYAN)

    y = 300
    f_strike = font(FONT_REG, 36)
    # Зачёркнутый текст (имитация)
    text_old = "«техническая хреновина»"
    draw_centered_text(draw, text_old, y, f_strike, fill=GRAY)
    # Линия зачёркивания
    bbox = draw.textbbox((0, 0), text_old, font=f_strike)
    tw = bbox[2] - bbox[0]
    cx = (W - tw) // 2
    draw.line([(cx, y + 22), (cx + tw, y + 22)], fill=GRAY, width=2)

    y += 100
    f_real = font(FONT_BOLD, 48)
    draw_centered_text(draw, "Реальный инструмент\nуправления", y, f_real, fill=WHITE)

    y += 160
    f_list = font(FONT_REG, 38)
    items = ["Бизнесом", "Процессами", "Контентом", "Продажами", "Даже творчеством"]
    for item in items:
        draw.text((140, y), "→", font=f_list, fill=CYAN)
        draw.text((190, y), item, font=f_list, fill=WHITE)
        y += 60

    # Статистика
    y += 60
    draw.line([(80, y), (W - 80, y)], fill=(30, 60, 80), width=1)
    y += 40
    f_stat = font(FONT_BOLD, 64)
    draw_centered_text(draw, "250 человек", y, f_stat, fill=ORANGE)
    y += 90
    f_stat_sub = font(FONT_REG, 34)
    draw_centered_text(draw, "уже построили свои системы\nНи у кого сложностей не было", y, f_stat_sub, fill=LIGHT_GRAY)

    img.save(OUT_DIR / "04_instrument.png")
    print("✅ Story 4: Instrument")


# ===== СТОРИС 5: ПОЧЕМУ САМИ =====
def story_5():
    img = Image.new("RGB", (W, H), BG_BLACK)
    draw = ImageDraw.Draw(img)
    gradient_bg(draw, W, H, (10, 10, 10), (15, 8, 20))

    f_title = font(FONT_BOLD, 38)
    draw.text((80, 200), "ПОЧЕМУ ВЫ ДОЛЖНЫ СДЕЛАТЬ ЭТО САМИ", font=f_title, fill=PURPLE)

    y = 340
    f_body = font(FONT_REG, 36)

    reasons = [
        ("01", "Никто не знает ваши\nпроцессы лучше вас", "Даже я."),
        ("02", "Система, построенная\nкем-то другим", "Не ваша система."),
        ("03", "Вы не сможете\nеё развивать", "Если не понимаете,\nкак она работает."),
    ]

    for num, text, sub in reasons:
        # Номер
        f_num = font(FONT_BOLD, 72)
        draw.text((80, y), num, font=f_num, fill=(50, 30, 60))
        # Текст
        draw_left_text(draw, text, 200, y + 10, f_body, fill=WHITE)
        # Подтекст
        f_sub = font(FONT_REG, 30)
        bbox_main = draw.textbbox((0, 0), text.split("\n")[0], font=f_body)
        lines_count = len(text.split("\n"))
        sub_y = y + 10 + lines_count * (bbox_main[3] - bbox_main[1] + 8) + 10
        draw_left_text(draw, sub, 200, sub_y, f_sub, fill=GRAY)
        y += 200 + (lines_count - 1) * 30

    img.save(OUT_DIR / "05_why_yourself.png")
    print("✅ Story 5: Why yourself")


# ===== СТОРИС 6: CTA =====
def story_6():
    img = Image.new("RGB", (W, H), BG_BLACK)
    draw = ImageDraw.Draw(img)
    gradient_bg(draw, W, H, (8, 18, 28), (5, 5, 15))

    f_label = font(FONT_REG, 28)
    draw.text((80, 250), "БЕСПЛАТНЫЙ МИНИ-КУРС", font=f_label, fill=CYAN)

    y = 360
    f_title = font(FONT_BOLD, 52)
    draw_centered_text(draw, "AI-инфраструктура", y, f_title, fill=WHITE)

    y += 100
    f_body = font(FONT_REG, 36)
    draw_centered_text(draw, "Объясняю суть инструментов.\nЧто с ними делать.\nС чего начать.", y, f_body, fill=LIGHT_GRAY)

    y += 200
    f_then = font(FONT_BOLD, 40)
    draw_centered_text(draw, "Дальше — вы сами.", y, f_then, fill=WHITE)

    # Блок ссылки
    y += 140
    # Рамка
    box_x1, box_y1 = 120, y
    box_x2, box_y2 = W - 120, y + 140
    # Скруглённая рамка (приближение)
    draw.rounded_rectangle(
        [(box_x1, box_y1), (box_x2, box_y2)],
        radius=20,
        outline=CYAN,
        width=2,
    )
    # Текст внутри
    f_link = font(FONT_BOLD, 42)
    link_text = "ai-infrastructura.ru"
    bbox = draw.textbbox((0, 0), link_text, font=f_link)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text(
        ((W - tw) // 2, box_y1 + (140 - th) // 2),
        link_text,
        font=f_link,
        fill=CYAN,
    )

    # Стрелка вверх
    y = box_y1 - 50
    draw_centered_text(draw, "↓", y, font(FONT_BOLD, 40), fill=CYAN)

    # Нижний текст
    f_bottom = font(FONT_REG, 26)
    draw_centered_text(draw, "Свайп вверх", H - 160, f_bottom, fill=GRAY)

    img.save(OUT_DIR / "06_cta.png")
    print("✅ Story 6: CTA")


# ===== ГЕНЕРАЦИЯ =====
if __name__ == "__main__":
    print(f"\n📸 Генерация сторис в {OUT_DIR}\n")
    story_1()
    story_2()
    story_3()
    story_4()
    story_5()
    story_6()
    print(f"\n✅ Готово! 6 сторис сохранены в:\n{OUT_DIR}\n")
