#!/usr/bin/env python3
"""
Карусель «Джарвис · Отчёт» с AI-фонами от DALL-E 3 + структурированный текст PIL.
Layout: tag сверху-слева, заголовок ниже, body — выровнен по левому краю.
"""
import json
import urllib.request
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HOME = Path.home()
OUT_DIR = HOME / "Workspace/Content/images/jarvis_dalle"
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

W, H = 1080, 1350
FONT_IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Arial.ttf"

ORANGE = (255, 140, 60)
CYAN = (120, 220, 240)
GREEN = (141, 240, 204)
WHITE = (255, 255, 255)
CREAM = (245, 238, 224)
GRAY = (180, 180, 180)


SLIDES = [
    # 1 — Сводка
    {
        "tag": "ДЖАРВИС НА СВЯЗИ",
        "title": "ОТЧЁТ\nЗА 14 ДНЕЙ",
        "body": [
            "▸  14 продуктов запущено",
            "▸  6 ботов в проде",
            "▸  3 лендинга свёрстано",
            "▸  43 AI-агента в команде",
            "▸  13 видео-аватаров",
            "▸  8+ контрактов",
        ],
        "accent": CYAN,
        "prompt": "Dark futuristic control center dashboard background, deep black base, glowing cyan and orange nodes connected by thin data lines, abstract AI network topology, minimalist cyberpunk aesthetic, vertical 9:16, darker bottom half for text overlay, no text no people no UI elements",
    },
    # 2 — Отдел продаж
    {
        "tag": "ОТДЕЛ ПРОДАЖ",
        "title": "221 СДЕЛКА\nАВТОМАТОМ",
        "body": [
            "сообщений ......... 2 426",
            "клиентов ............. 512",
            "конверсия ......... 43 %",
            "uptime ........... 98.4 %",
            "пик 19-20 апр  700-800/день",
        ],
        "accent": ORANGE,
        "prompt": "Dark cyberpunk sales funnel visualization, glowing orange particles flowing through pipeline, neon CRM dashboard background, deep black with bright accent lights, abstract conversion flow, minimalist tech aesthetic, vertical 9:16, no text no characters",
    },
    # 3 — Отдел медиа
    {
        "tag": "ОТДЕЛ МЕДИА · INSTAGRAM",
        "title": "417 834\nПРОСМОТРА",
        "body": [
            "охват аккаунтов  220 992",
            "подписчики ......... 7 487",
            "Reels — 95.7 % трафика",
            "топ-видео .......... 218 000",
        ],
        "accent": CYAN,
        "prompt": "Dark futuristic data analytics dashboard, glowing cyan upward graphs and bar charts, neon engagement metrics visualization, deep black background, abstract media stream nodes, cyberpunk aesthetic, vertical 9:16, no text no people",
    },
    # 4 — 3 школы
    {
        "tag": "ОТДЕЛ ОБУЧЕНИЯ",
        "title": "3 ШКОЛЫ\nЗА 14 ДНЕЙ",
        "body": [
            "Параллельно.",
            "Без копирайтера и дизайнера.",
            "",
            "Программа в 31 модуль —",
            "написана нейросетью.",
        ],
        "accent": ORANGE,
        "prompt": "Three glowing parallel hexagonal modules connected by neon lines, dark cyberpunk education panel, deep black background with orange accents, abstract learning architecture, minimalist tech, vertical 9:16, no text no people",
    },
    # 5 — Контент-завод
    {
        "tag": "КОНТЕНТ-ЗАВОД",
        "title": "13 ВИДЕО\nАВАТАРА",
        "body": [
            "voice-файлов ............ 12",
            "AE-монтаж ................. 4",
            "production-цикл .. 25 мин/ролик",
            "",
            "Камеры не использовались.",
        ],
        "accent": CYAN,
        "prompt": "Dark futuristic content factory assembly line, glowing cyan video frames moving through neon production pipeline, abstract media manufacturing, deep black cyberpunk aesthetic, vertical 9:16, no text no people",
    },
    # 6 — Deploy
    {
        "tag": "DEPLOY-ОТДЕЛ",
        "title": "ВОРОНКА\nЗА 4 ЧАСА",
        "body": [
            "статей в Telegraph ........ 43",
            "Python/Bash скриптов .. 12",
            "тем форума ................ 7",
            "",
            "Следующая — 40 минут.",
        ],
        "accent": ORANGE,
        "prompt": "Dark cyberpunk DevOps deployment timeline, glowing orange progress nodes connected by neon code streams, abstract terminal interface, deep black tech background, minimalist futuristic, vertical 9:16, no text no people",
    },
    # 7 — Юридика
    {
        "tag": "ЮРИДИЧЕСКИЙ ОТДЕЛ",
        "title": "8+ ДОГОВОРОВ\nПОД ПОДПИСЬ",
        "body": [
            "▸  TG-боты с CRM (3 типа)",
            "▸  Образовательные программы",
            "▸  Инфопродукт-пакет",
            "▸  Кейтеринг и общепит",
            "▸  Субподрядчики",
            "",
            "Генератор PDF на Python.",
        ],
        "accent": CYAN,
        "prompt": "Dark cyberpunk holographic legal documents floating in grid, glowing cyan paper layers with subtle stamps, abstract paperwork interface, deep black tech background, minimalist futuristic aesthetic, vertical 9:16, no text no characters",
    },
    # 8 — AI-команда
    {
        "tag": "AI-КОМАНДА",
        "title": "43 АГЕНТА\nВ СИСТЕМЕ",
        "body": [
            "▸  Маркетинг .............. 9",
            "▸  Разработка ............ 8",
            "▸  Контент-продакшн .. 12",
            "▸  Дизайн / UX ............ 2",
            "▸  Управление .......... 6",
            "",
            "37 перезапущено за период.",
        ],
        "accent": GREEN,
        "prompt": "Dark cyberpunk multi-agent orchestration tree, central glowing green orb connected to multiple subordinate nodes by neon lines, abstract AI command structure, deep black tech background, minimalist futuristic, vertical 9:16, no text no people",
    },
    # 9 — Audit
    {
        "tag": "AUDIT · 14 ДНЕЙ",
        "title": "ВСЕ СИСТЕМЫ\nЗЕЛЁНЫЕ",
        "body": [
            "🟢  Контент · 417k",
            "🟢  14 продуктов",
            "🟢  43 агента",
            "🟢  221 сделка автомат",
            "🟢  3 школы запущены",
            "🟢  8+ договоров",
            "",
            "СТАТУС: ИДЁТ В РОСТ",
        ],
        "accent": GREEN,
        "prompt": "Dark cyberpunk system status panel, glowing green check marks and status indicators in vertical column, neon dashboard with all-systems-go aesthetic, deep black background, minimalist tech, vertical 9:16, no text no characters",
    },
    # 10 — CTA
    {
        "tag": "ХОЧЕШЬ ТАКУЮ ЖЕ?",
        "title": "ДВА ПУТИ",
        "body": [
            "Мини-курс · 4 900 ₽",
            "ai-infrastructura.ru",
            "",
            "17 поток · 49 000 ₽",
            "до 20 мая · 1 июня старт",
            "aiengineer-17.ru",
            "",
            "Ссылки в шапке профиля ↑",
        ],
        "accent": ORANGE,
        "prompt": "Dark cyberpunk gateway with two glowing portal paths splitting forward, neon orange and cyan choice diagram, abstract future-direction visualization, deep black tech background, minimalist futuristic, vertical 9:16, no text no people",
    },
]


def generate_dalle(prompt: str, idx: int) -> Path:
    """Генерирует фон через DALL-E 3, возвращает путь к файлу."""
    bg_path = OUT_DIR / f"{idx:02d}_bg.png"
    if bg_path.exists():
        print(f"  [skip bg] {bg_path.name} already exists")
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


def crop_to_4_5(img: Image.Image) -> Image.Image:
    """Crop 1024x1792 → 4:5 (1080x1350) center-crop vertically."""
    src_w, src_h = img.size
    target_ratio = W / H  # 0.8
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


def darken_for_text(img: Image.Image) -> Image.Image:
    """Затемняет изображение чтобы текст был читаем."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    # Радиальный градиент: тёмный в центре где текст
    od.rectangle([(0, 0), (W, H)], fill=(0, 0, 0, 90))  # base 35% darken
    img_rgba = img.convert("RGBA")
    img_rgba = Image.alpha_composite(img_rgba, overlay)
    return img_rgba.convert("RGB")


def render_slide(slide: dict, idx: int) -> Path:
    bg_path = generate_dalle(slide["prompt"], idx)
    bg = Image.open(bg_path).convert("RGB")
    bg = crop_to_4_5(bg)
    bg = darken_for_text(bg)

    draw = ImageDraw.Draw(bg)

    # === LAYOUT ===
    LEFT_PAD = 80
    text_x = LEFT_PAD

    # Tag (верх-лево, мелко, серым/cream)
    tag_font = ImageFont.truetype(FONT_BOLD, 26)
    y = 80
    tag = f"⬢  {slide['tag']}"
    draw.text((text_x, y), tag, font=tag_font, fill=GRAY)

    # Underline тонкая полоса
    y += 38
    line_w = 100
    draw.rectangle([(text_x, y), (text_x + line_w, y + 3)], fill=slide["accent"])

    # Title — большой, по левому краю
    y += 48
    title_lines = slide["title"].split("\n")
    # Подбираем размер чтобы влезло в W - 2*LEFT_PAD
    max_w = W - LEFT_PAD - 60
    title_size = 110
    while title_size > 60:
        f = ImageFont.truetype(FONT_IMPACT, title_size)
        widest = max(f.getlength(line) for line in title_lines)
        if widest <= max_w:
            break
        title_size -= 6
    title_font = ImageFont.truetype(FONT_IMPACT, title_size)
    asc, desc = title_font.getmetrics()
    title_line_h = asc + desc + 6
    for line in title_lines:
        draw.text((text_x, y), line, font=title_font, fill=WHITE)
        y += title_line_h

    # Spacing
    y += 28

    # Body — выровнен по левому краю, моноширинный для табличной части
    body_size = 36
    body_font = ImageFont.truetype(FONT_BOLD, body_size)
    asc, desc = body_font.getmetrics()
    body_line_h = asc + desc + 14

    for line in slide["body"]:
        if not line:
            y += int(body_line_h * 0.5)
            continue
        # Цвет: если строка содержит цифры таблицы (точка-точка-точка-цифры) — мягкий cream
        # Иначе — белый
        color = WHITE
        # Если строка с маркером ▸  → акцент
        if line.startswith("▸") or line.startswith("🟢"):
            color = WHITE
        draw.text((text_x, y), line, font=body_font, fill=color)
        y += body_line_h

    # Footer — низ-лево, мелко
    footer_font = ImageFont.truetype(FONT_BOLD, 18)
    footer = "▰▱▰▱  ДЖАРВИС · 12-26 АПР · AI-ИНФРАСТРУКТУРА"
    draw.text((text_x, H - 50), footer, font=footer_font, fill=(160, 160, 160))

    # Накладываем тонкую вертикальную полосу-акцент в левом краю
    accent_bar_y_start = 60
    accent_bar_y_end = H - 80
    accent_bar_x = 30
    draw.rectangle(
        [(accent_bar_x, accent_bar_y_start), (accent_bar_x + 4, accent_bar_y_end)],
        fill=slide["accent"],
    )

    out = OUT_DIR / f"{idx:02d}_jarvis.png"
    bg.save(out, "PNG", optimize=True)
    return out


def main():
    print(f"Generating {len(SLIDES)} slides via DALL-E 3 + PIL composition")
    for i, slide in enumerate(SLIDES, 1):
        print(f"\n[{i}/10] {slide['tag']}")
        try:
            out = render_slide(slide, i)
            print(f"  ✅ slide saved · {out.stat().st_size // 1024} KB")
        except urllib.error.HTTPError as e:
            print(f"  ❌ HTTP {e.code}: {e.read().decode()[:300]}")
            time.sleep(15)  # rate limit cooldown
        except Exception as e:
            print(f"  ❌ {type(e).__name__}: {e}")
        time.sleep(2)  # spacing between requests
    print(f"\n✅ Готово: {OUT_DIR}")


if __name__ == "__main__":
    main()
