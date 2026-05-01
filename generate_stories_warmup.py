#!/usr/bin/env python3
"""
8 stories 1080x1920 для прогрева к мини-курсу ai-infrastructura.ru
DALL-E 3 фоны + PIL композиция текста с левым выравниванием.
"""
import json, urllib.request, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HOME = Path.home()
OUT_DIR = HOME / "Workspace/Content/images/stories_warmup_2026_04_26"
OUT_DIR.mkdir(parents=True, exist_ok=True)

KEY = None
for envfile in (HOME / "Workspace/Dev/active").rglob(".env"):
    try:
        for line in envfile.read_text().splitlines():
            if line.startswith("OPENAI_API_KEY="):
                KEY = line.split("=", 1)[1].strip().strip('"').strip("'")
                break
    except Exception:
        pass
    if KEY:
        break

W, H = 1080, 1920
FONT_IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Arial.ttf"

ORANGE = (255, 140, 60)
CYAN = (120, 220, 240)
GREEN = (141, 240, 204)
RED = (255, 90, 110)
WHITE = (255, 255, 255)
CREAM = (245, 238, 224)
GRAY = (200, 200, 200)


SLIDES = [
    # 1 — HOOK
    {
        "tag": "ЧЕСТНО",
        "title": "ПОМНИШЬ?",
        "body": [
            "3-4 месяца назад слово",
            "MCP звучало как",
            "заклинание из фильма",
            "про хакеров.",
            "",
            "Скиллы. Субагенты.",
            "Хуки. Оркестратор.",
            "",
            "Мозг складывался пополам.",
        ],
        "accent": CYAN,
        "prompt": "Dark cyberpunk question mark glyph dissolving into glowing data particles, deep black background, neon cyan light streaks, mysterious tech atmosphere, vertical 9:16 portrait, no text, minimalist sci-fi",
    },
    # 2 — ЭВОЛЮЦИЯ
    {
        "tag": "ПАТТЕРН",
        "title": "ВЧЕРА — ШОК\nЗАВТРА — ШУМ",
        "body": [
            "2023 · промпт-инжиниринг",
            "сейчас: умеет школьник",
            "",
            "2024 · API, токены",
            "сейчас: в каждом сервисе",
            "",
            "2025 · MCP, скиллы",
            "сейчас: по умолчанию",
            "",
            "2026 · оркестратор",
            "через полгода: кнопка",
        ],
        "accent": ORANGE,
        "prompt": "Dark futuristic timeline visualization with glowing milestones connected by neon lines descending vertically, cyberpunk aesthetic, deep black with orange accents, abstract evolution diagram, vertical 9:16, no text, minimalist tech",
    },
    # 3 — РЕАЛЬНОСТЬ
    {
        "tag": "СЕЙЧАС",
        "title": "ВСЁ\nВСТРОЕНО",
        "body": [
            "Открываешь Claude Code —",
            "MCP уже там.",
            "Скиллы — уже там.",
            "Субагенты — уже там.",
            "",
            "Не нужно ничего изучать",
            "в академическом смысле.",
            "",
            "Только начать делать.",
        ],
        "accent": GREEN,
        "prompt": "Dark cyberpunk control panel interface with all systems lit green, plug-and-play modules glowing in unison, abstract ready-state dashboard, deep black background, minimalist futuristic, vertical 9:16, no text",
    },
    # 4 — ОТМАЗКА (red flag)
    {
        "tag": "ПОПАДАЕТСЯ",
        "title": "«Я ТВОРЧЕСКИЙ.\nТЕХНИЧКА —\nНЕ МОЁ»",
        "body": [
            "«Найду вайбкодера-",
            "партнёра, сяду накидывать",
            "идеи, он реализует»",
            "",
            "Так это не работает.",
        ],
        "accent": RED,
        "prompt": "Dark moody artistic split image, broken creative palette dissolving into static, abstract failure of hand-off concept, deep black with red warning accents, minimalist cinematic, vertical 9:16, no text, no people",
    },
    # 5 — ПРАВДА
    {
        "tag": "ПОЧЕМУ",
        "title": "ИДЕЙ У ИИ\nБОЛЬШЕ ЧЕМ\nУ ТЕБЯ",
        "body": [
            "Передашь идею человеку —",
            "он пойдёт к ИИ.",
            "И перековеркает её",
            "через своё восприятие.",
            "",
            "От идеи останется название.",
        ],
        "accent": ORANGE,
        "prompt": "Dark cyberpunk infinite mirror reflections of fragmenting idea seeds, glowing orange particles cascading and being reshaped, abstract concept distortion, deep black background, minimalist surreal, vertical 9:16, no text no people",
    },
    # 6 — ЦИФРА
    {
        "tag": "ФАКТ",
        "title": "250\nЧЕЛОВЕК",
        "body": [
            "Уже отучил строить",
            "многоагентные системы.",
            "",
            "Сложностей не было",
            "ни у кого.",
            "",
            "Они взяли на себя",
            "ответственность разобраться.",
        ],
        "accent": GREEN,
        "prompt": "Dark cyberpunk crowd of glowing connected human-shaped nodes forming a network constellation, deep black background, soft green accent lights, abstract community of builders, minimalist futuristic, vertical 9:16, no text no faces",
    },
    # 7 — СУТЬ
    {
        "tag": "ЛЮБОЙ ПИШЕТ",
        "title": "«КАКИЕ\nПРОЦЕССЫ\nАВТОМАТИЗИРОВАТЬ?»",
        "body": [
            "Откуда я знаю",
            "чем именно ты занимаешься?",
            "",
            "Любые процессы.",
            "Вообще любые.",
            "",
            "Но проделать это",
            "ты должен сам.",
        ],
        "accent": CYAN,
        "prompt": "Dark cyberpunk control center with multiple business process flows running in parallel as glowing cyan rivers of data, abstract operational dashboard, deep black background, minimalist tech, vertical 9:16, no text no people",
    },
    # 8 — CTA
    {
        "tag": "СТАРТ",
        "title": "МИНИ-КУРС\n4 900 ₽",
        "body": [
            "3 урока за вечер.",
            "Соберёшь первого агента.",
            "",
            "Я объясняю суть",
            "инструментов и с чего",
            "начать путь.",
            "",
            "Дальше — ты сам.",
            "",
            "→ ai-infrastructura.ru",
        ],
        "accent": ORANGE,
        "prompt": "Dark cyberpunk gateway portal opening into glowing path forward, neon orange light beams converging into start point, abstract beginning visualization, deep black background, minimalist epic tech, vertical 9:16, no text no people",
    },
]


def generate_dalle(prompt: str, idx: int) -> Path:
    bg_path = OUT_DIR / f"{idx:02d}_bg.png"
    if bg_path.exists():
        print(f"  [skip bg] {bg_path.name} exists")
        return bg_path
    req = urllib.request.Request(
        "https://api.openai.com/v1/images/generations",
        data=json.dumps({
            "model": "dall-e-3",
            "prompt": prompt,
            "n": 1,
            "size": "1024x1792",
            "quality": "standard",
        }).encode(),
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
    )
    r = urllib.request.urlopen(req, timeout=120)
    data = json.loads(r.read())
    url = data["data"][0]["url"]
    img_bytes = urllib.request.urlopen(url, timeout=30).read()
    bg_path.write_bytes(img_bytes)
    print(f"  ✅ bg saved · {len(img_bytes)//1024} KB")
    return bg_path


def crop_to_9_16(img: Image.Image) -> Image.Image:
    """1024x1792 (~9:15.75) → 1080x1920 (9:16). Подгоняем + центр-кроп."""
    src_w, src_h = img.size
    target_ratio = W / H  # 0.5625
    src_ratio = src_w / src_h
    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        img = img.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        img = img.crop((0, top, src_w, top + new_h))
    return img.resize((W, H), Image.LANCZOS)


def darken(img: Image.Image) -> Image.Image:
    """Сильное затемнение для читаемости текста (text-overlay friendly)."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    # Базовое затемнение
    od.rectangle([(0, 0), (W, H)], fill=(0, 0, 0, 110))
    # Усиление снизу под основной текст
    fade_start = int(H * 0.25)
    for y in range(fade_start, H):
        a = int(120 * ((y - fade_start) / (H - fade_start)) ** 1.2)
        od.line([(0, y), (W, y)], fill=(0, 0, 0, min(a, 200)))
    img_rgba = img.convert("RGBA")
    img_rgba = Image.alpha_composite(img_rgba, overlay)
    return img_rgba.convert("RGB")


def render_slide(slide: dict, idx: int) -> Path:
    bg_path = generate_dalle(slide["prompt"], idx)
    bg = Image.open(bg_path).convert("RGB")
    bg = crop_to_9_16(bg)
    bg = darken(bg)

    draw = ImageDraw.Draw(bg)

    LEFT_PAD = 90
    text_x = LEFT_PAD

    # Tag
    tag_font = ImageFont.truetype(FONT_BOLD, 32)
    y = 180
    draw.text((text_x, y), f"⬢  {slide['tag']}", font=tag_font, fill=GRAY)

    y += 50
    line_w = 120
    draw.rectangle([(text_x, y), (text_x + line_w, y + 4)], fill=slide["accent"])

    # Title — большой, выровнен слева
    y += 70
    title_lines = slide["title"].split("\n")
    max_w = W - LEFT_PAD - 80
    title_size = 160
    while title_size > 70:
        f = ImageFont.truetype(FONT_IMPACT, title_size)
        widest = max(f.getlength(line) for line in title_lines)
        if widest <= max_w:
            break
        title_size -= 6
    title_font = ImageFont.truetype(FONT_IMPACT, title_size)
    asc, desc = title_font.getmetrics()
    title_line_h = asc + desc + 8
    for line in title_lines:
        draw.text((text_x, y), line, font=title_font, fill=WHITE)
        y += title_line_h

    y += 60

    # Body
    body_size = 44
    body_font = ImageFont.truetype(FONT_BOLD, body_size)
    asc, desc = body_font.getmetrics()
    body_line_h = asc + desc + 16

    for line in slide["body"]:
        if not line:
            y += int(body_line_h * 0.55)
            continue
        # Если строка с маркером → акцент
        color = WHITE
        if line.startswith("→"):
            color = slide["accent"]
        draw.text((text_x, y), line, font=body_font, fill=color)
        y += body_line_h

    # Footer
    footer_font = ImageFont.truetype(FONT_BOLD, 22)
    footer_text = "▰▱▰▱  AI-ИНФРАСТРУКТУРА · СВАЙП"
    if idx == len(SLIDES):
        footer_text = "▰▱▰▱  ai-infrastructura.ru"
    draw.text((text_x, H - 100), footer_text, font=footer_font, fill=(180, 180, 180))

    # Вертикальная полоса-акцент слева
    draw.rectangle(
        [(40, 160), (44, H - 130)],
        fill=slide["accent"],
    )

    out = OUT_DIR / f"{idx:02d}_story.png"
    bg.save(out, "PNG", optimize=True)
    return out


def main():
    print(f"Generating {len(SLIDES)} stories")
    for i, slide in enumerate(SLIDES, 1):
        print(f"\n[{i}/{len(SLIDES)}] {slide['tag']} · {slide['title'][:30]}")
        try:
            out = render_slide(slide, i)
            print(f"  ✅ saved · {out.stat().st_size // 1024} KB")
        except urllib.error.HTTPError as e:
            print(f"  ❌ HTTP {e.code}: {e.read().decode()[:300]}")
            time.sleep(15)
        except Exception as e:
            print(f"  ❌ {type(e).__name__}: {e}")
        time.sleep(2)
    print(f"\n✅ Готово: {OUT_DIR}")


if __name__ == "__main__":
    main()
