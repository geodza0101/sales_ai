#!/usr/bin/env python3
"""
Карусель формата "текстовый блогер":
фото как фон (ты виден) + законченная мысль текстом 2-5 строк на каждом слайде.
1080x1350 Instagram feed carousel.
"""

from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFont

HOME = Path.home()
PHOTOS_DIR = HOME / "Desktop/фото"
OUT_DIR = HOME / "Workspace/Content/images/carousel_architector"

W, H = 1080, 1350
SIDE_PAD = 80

FONT_IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Arial.ttf"

ORANGE = (255, 140, 60)
WHITE = (255, 255, 255)
CREAM = (245, 238, 224)

# (photo, title, body_paragraphs, photo_focus)
# title может быть пустым — тогда только body.
# photo_focus: "top" (сохранить лицо сверху) / "center" / "bottom"
SLIDES = [
    (
        "2026-04-17 20.00.59.jpg",
        "ПРОБЛЕМА НЕ В ЛЕНИ",
        [
            "Большинство людей, которые хотят «разобраться",
            "в ИИ», делают одно и то же.",
            "Скачивают ChatGPT. Пишут пару промптов.",
            "«Ну окей, прикольно» — и возвращаются",
            "к своей обычной жизни.",
            "Приложения, таблицы, ручной контроль.",
            "Всё как было.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.01.44.jpg",
        "ЧТО СТРОИТЬ?",
        [
            "Проблема в том, что никто не показал им —",
            "ЧТО именно строить.",
            "",
            "Следующие 1-2 года изменят не рынок труда.",
            "А конкретно тебя лично.",
            "Если успеешь.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.00.54.jpg",
        "ЦИФРОВОЙ ДВОЙНИК",
        [
            "Представь, что у тебя есть цифровой двойник.",
            "Не чат-бот, который отвечает на вопросы.",
            "Полноценная копия твоего мышления —",
            "с твоей психологией, опытом, книгами,",
            "наставниками, принципами, здоровьем,",
            "распорядком дня, бизнес-логикой.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.01.09.jpg",
        "ЧТО ОН ДЕЛАЕТ",
        [
            "Ходит с тобой на созвоны.",
            "Фиксирует договорённости.",
            "Понимает юридику твоих контрактов.",
            "Ведёт бухгалтерию. Находит клиентов. Продаёт.",
            "И при этом — думает КАК ТЫ.",
            "А не как безликий ИИ из коробки.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.00.59.jpg",
        "АРМИЯ СУБАГЕНТОВ",
        [
            "За клоном — армия субагентов.",
            "Каждый заточен под конкретную задачу.",
            "Вместе они закрывают то,",
            "на что раньше уходили часы твоего времени",
            "или зарплаты людей.",
            "Ты — на три шага впереди.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.01.44.jpg",
        "ПРИЛОЖЕНИЯ УМРУТ",
        [
            "Счётчик калорий. Таск-менеджер.",
            "CRM. Планировщик.",
            "Сотни отдельных инструментов,",
            "между которыми ты переключаешься",
            "и теряешь контекст.",
            "Перед собственным цифровым клоном —",
            "ни одно из них не устоит.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.02.17.jpg",
        "ЧЕСТНО",
        [
            "Я не всемогущий.",
            "У меня нет твоего опыта, насмотренности,",
            "твоей жизни.",
            "Если ты старше или глубже меня —",
            "ты быстро превзойдёшь то, что я передам.",
            "И это хорошо.",
            "Потому что клон строится под ТЕБЯ.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.01.23.jpg",
        "ОЦИФРОВКА",
        [
            "Интервью, видеозаписи, обучения.",
            "Прочитанные книги.",
            "Психологические практики.",
            "Генеалогия. История болезней. Травмы.",
            "Цифровой след — соцсети, сайты, презентации.",
            "Всё, что ты осознал о себе —",
            "идёт в дело.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.01.17.jpg",
        "ФИЛЬТР ИДЕНТИЧНОСТИ",
        [
            "Внешние авторитеты и наставники",
            "тоже включаются в систему.",
            "Но сквозь фильтр твоей идентичности.",
            "Клон обращается к ним —",
            "и остаётся ТОБОЙ.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.01.54.jpg",
        "ОДИН РАЗ И НАДОЛГО",
        [
            "Есть ловушка, в которую попадают почти все:",
            "учат нейронки, потом ещё, потом ещё.",
            "Бесконечный цикл переобучения.",
            "Инструмент подбирается так, чтобы",
            "не ты его переучивал,",
            "а армия роботов обновляла себя сама.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.02.06.jpg",
        "ЖИВАЯ РАЗВЕДКА 24/7",
        [
            "Твои агенты подхватывают актуальные знания",
            "из всех источников — соцсети,",
            "исследования, публикации.",
            "Живая онлайн-разведка с ежедневными",
            "обновлениями.",
            "А MCP-протоколы дают встраивание",
            "в любые внешние системы.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.00.59.jpg",
        "АРХИТЕКТУРА",
        [
            "Сначала рисуем. Визуализируем потоки.",
            "Где агенты взаимодействуют,",
            "где могут конфликтовать.",
            "У каждого субагента свои скилзы,",
            "хуки, MCP-подключения.",
            "Часть работает в Kubernetes-изоляции.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.01.44.jpg",
        "МЕТРИКИ НА ПОЛГОДА",
        [
            "Перед разработкой — стратегическая сессия.",
            "Юнит-экономика. Метрики на полгода вперёд.",
            "LTV. Конверсия. ФОТ.",
            "Высвобождение времени.",
            "Чтобы через полгода оценить результат",
            "не по ощущениям, а по факту.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.02.33.jpg",
        "СИНГУЛЯРНОСТЬ КЛОНА",
        [
            "Оцифрованная личность через вайбкодинг",
            "передаётся агентам на улучшение.",
            "Система начинает развиваться сама.",
            "Клон идёт вперёд вместе с тобой.",
            "Это я называю сингулярностью клона.",
            "И на этом ты получаешь белый пояс",
            "ИИ-архитектора.",
        ],
        "top",
    ),
    (
        "2026-04-17 20.02.43.jpg",
        "ПЕРЕХОДИ ПО ССЫЛКЕ ↑",
        [
            "Ссылка в шапке профиля →",
            "там полный разбор программы",
            "ИИ-архитектора.",
            "",
            "А под этой каруселью —",
            "основные смыслы поста.",
            "",
            "Берём не всех.",
        ],
        "top",
    ),
]


def prep_photo(src: Path, focus: str = "top") -> Image.Image:
    img = Image.open(src).convert("RGB")
    src_ratio = img.width / img.height
    target_ratio = W / H

    if src_ratio > target_ratio:
        new_w = int(img.height * target_ratio)
        left = (img.width - new_w) // 2
        img = img.crop((left, 0, left + new_w, img.height))
    else:
        new_h = int(img.width / target_ratio)
        if focus == "top":
            top = 0
        elif focus == "bottom":
            top = img.height - new_h
        else:
            top = (img.height - new_h) // 2
        top = max(0, min(top, img.height - new_h))
        img = img.crop((0, top, img.width, top + new_h))

    img = img.resize((W, H), Image.LANCZOS)
    return img


def compose_text_panel(
    img: Image.Image,
    title: str,
    body_lines: list[str],
) -> Image.Image:
    """Тёмная плашка снизу + градиент-фейд вверх."""
    # Подберём размеры шрифтов
    max_body = max(len(l) for l in body_lines if l) if any(body_lines) else 0
    n_body = len([l for l in body_lines if l])

    # body size: компактнее, но читаемо
    if max_body <= 30:
        body_size = 42
    elif max_body <= 42:
        body_size = 38
    elif max_body <= 52:
        body_size = 34
    else:
        body_size = 30

    title_size = 52 if title else 0

    body_font = ImageFont.truetype(FONT_BOLD, body_size)
    title_font = ImageFont.truetype(FONT_IMPACT, title_size) if title else None

    body_ascent, body_descent = body_font.getmetrics()
    body_line_h = body_ascent + body_descent + 12

    title_h = 0
    if title_font:
        t_asc, t_desc = title_font.getmetrics()
        title_h = t_asc + t_desc

    # Layout: title + 24px gap + accent line + 30px + body
    pad_top = 70
    pad_bottom = 90
    accent_gap_top = 24
    accent_h = 6
    accent_gap_bottom = 38
    text_block_h = (
        pad_top
        + title_h
        + (accent_gap_top + accent_h + accent_gap_bottom if title_font else 0)
        + body_line_h * len(body_lines)
        + pad_bottom
    )
    text_block_h = min(text_block_h, int(H * 0.62))
    panel_top = H - text_block_h

    # Gradient fade above panel (от прозрачного до тёмного)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_ov = ImageDraw.Draw(overlay)

    fade_height = 180
    fade_start = max(0, panel_top - fade_height)
    for y in range(fade_start, panel_top):
        alpha = int(230 * ((y - fade_start) / fade_height) ** 1.5)
        draw_ov.line([(0, y), (W, y)], fill=(0, 0, 0, alpha))

    # Solid dark panel
    draw_ov.rectangle([(0, panel_top), (W, H)], fill=(0, 0, 0, 235))

    img_rgba = img.convert("RGBA")
    img_rgba = Image.alpha_composite(img_rgba, overlay)
    composed = img_rgba.convert("RGB")

    # Slight darken on top for cohesion
    top_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    t_draw = ImageDraw.Draw(top_overlay)
    for y in range(0, 150):
        alpha = int(90 * (1 - y / 150))
        t_draw.line([(0, y), (W, y)], fill=(0, 0, 0, alpha))
    composed_rgba = composed.convert("RGBA")
    composed_rgba = Image.alpha_composite(composed_rgba, top_overlay)
    composed = composed_rgba.convert("RGB")

    # Draw text
    draw = ImageDraw.Draw(composed)
    y = panel_top + pad_top

    if title_font:
        t_w = title_font.getlength(title)
        draw.text(((W - t_w) / 2, y), title, font=title_font, fill=CREAM)
        y += title_h + accent_gap_top

        # Orange accent line
        line_w = 120
        draw.rectangle(
            [((W - line_w) / 2, y), ((W + line_w) / 2, y + accent_h)],
            fill=ORANGE,
        )
        y += accent_h + accent_gap_bottom

    for line in body_lines:
        if not line:
            y += int(body_line_h * 0.5)
            continue
        w = body_font.getlength(line)
        draw.text(((W - w) / 2, y), line, font=body_font, fill=WHITE)
        y += body_line_h

    return composed


def render_slide(idx: int, photo_file: str, title: str, body: list[str], focus: str):
    src = PHOTOS_DIR / photo_file
    img = prep_photo(src, focus)
    img = compose_text_panel(img, title, body)
    out = OUT_DIR / f"{idx:02d}_slide.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG", optimize=True)
    return out


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Rendering {len(SLIDES)} slides → {OUT_DIR}")
    for i, (photo, title, body, focus) in enumerate(SLIDES, 1):
        out = render_slide(i, photo, title, body, focus)
        kb = out.stat().st_size // 1024
        print(f"  ✅ {i:02d}: {title:<30} ({kb} KB)")
    print(f"\n✅ Done: {len(SLIDES)}/{len(SLIDES)} slides")


if __name__ == "__main__":
    main()
