#!/usr/bin/env python3
"""
Генератор сторис для прогрева через Nano Banana 2 (Google Gemini Image).
Сохраняет вертикальные картинки 1080x1920 в указанную папку.
"""

import requests
import json
import base64
import os
import sys
import time
from pathlib import Path

# API Key из контент-завода
ENV_PATH = Path.home() / "Workspace/Dev/active/Отдел маркетинга/Agent контент завод/.env"


def load_api_key():
    with open(ENV_PATH) as f:
        for line in f:
            if line.startswith("OPENROUTER_API_KEY="):
                return line.strip().split("=", 1)[1]
    raise ValueError("OPENROUTER_API_KEY not found in .env")


def generate_story_image(prompt: str, output_path: str, model: str = "google/gemini-3.1-flash-image-preview") -> dict:
    """Генерирует одну сторис-картинку через Nano Banana 2."""
    key = load_api_key()

    full_prompt = (
        "Generate a VERTICAL image in portrait orientation (9:16 aspect ratio, 1080x1920 pixels, "
        "Instagram Story format). " + prompt
    )

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [{"role": "user", "content": full_prompt}],
        },
        timeout=120,
    )

    data = response.json()
    msg = data.get("choices", [{}])[0].get("message", {})
    images = msg.get("images", [])
    cost = data.get("usage", {}).get("cost", 0)

    if not images:
        return {"success": False, "error": "No images returned", "cost": cost}

    for img in images:
        if isinstance(img, dict) and img.get("type") == "image_url":
            url = img["image_url"]["url"]
            if url.startswith("data:"):
                b64_data = url.split(",", 1)[1]
                img_bytes = base64.b64decode(b64_data)
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, "wb") as f:
                    f.write(img_bytes)
                return {
                    "success": True,
                    "path": output_path,
                    "size_kb": len(img_bytes) // 1024,
                    "cost": cost,
                }

    return {"success": False, "error": "Could not parse image", "cost": cost}


# === СЕРИИ СТОРИС ===

STORIES_DAY1 = [
    {
        "name": "01_milla_jovovich",
        "prompt": (
            "Pure black background #0D0D0D. Bold white modern sans-serif text centered: "
            '"Милла Йовович\nтеперь пишет код.\n\nАктриса из «Пятого элемента»\nвыпустила MemPalace —\nopen-source инструмент\nдля памяти ИИ-агентов.\n\n100% в бенчмарке.\n500 из 500." '
            "Small text at bottom in gray: 'GitHub: Milla J — апрель 2026'. "
            "Clean dark cyberpunk aesthetic. No decorations, no emojis."
        ),
    },
    {
        "name": "02_larisa_quote",
        "prompt": (
            "Pure black background #0D0D0D. Large quotation marks in dark gray at top. "
            'White italic text centered: "Я просто от себя в шоке.\nТы понимаешь, что любую\nсвою идею можешь\nреализовать." '
            "Below in small orange #FF9500 text: 'Лариса — инженер из авиастроения'. "
            "Below that in small gray: 'Первый продукт — за 1 неделю. С нуля.' "
            "Minimalist, no decorations."
        ),
    },
    {
        "name": "03_deploy_block6",
        "prompt": (
            "Pure black background #0D0D0D. "
            'Top: small gray text "Блок 6 / Деплой и Docker". '
            'Center: large bold white text: "Задеплой мой проект\nна сервер.\n\nОдна команда.\n5 минут.\nРаботает 24/7." '
            'Bottom: small gray italic text: "Пока ты спишь — твой бот продаёт." '
            "Clean, minimal, no emojis."
        ),
    },
    {
        "name": "04_autonomous_block9",
        "prompt": (
            "Pure black background #0D0D0D. "
            'Top: small blue #007AFF text "Блок 9 / Автономные системы". '
            'Center: bold white text: "MCP — это USB-C\nдля искусственного\nинтеллекта.\n\nОдин протокол.\nБазы данных.\nGitHub. Slack.\nБраузер." '
            'Bottom: small orange #FF9500 text: "Подключил раз —\nуправляешь обычным языком." '
            "Minimalist cyberpunk. No decorations."
        ),
    },
    {
        "name": "05_cliffhanger",
        "prompt": (
            "Pure black background #0D0D0D. "
            'Center: bold white text, large font: "Голливудские актрисы\nуже кодят.\n\nИнженеры из авиастроения\nсобирают продукты\nза неделю.\n\nА ты?" '
            'Bottom: small gray text: "Завтра — истории людей,\nкоторые зашли в 3%." '
            "Dark, dramatic, no emojis, no decorations."
        ),
    },
]

STORIES_DAY2 = [
    {
        "name": "01_sergey_quote",
        "prompt": (
            "Pure black background #0D0D0D. Large quotation marks in dark gray. "
            'White italic text centered: "Георгий вложил мне\nв руки палочку\nвсемогущества.\n\nНе надо искать\nподрядчиков —\nя могу придумать\nи сразу начать." '
            "Below in small orange #FF9500 text: 'Сергей Авакян — топ-100 Wildberries'. "
            "Minimalist, no decorations."
        ),
    },
    {
        "name": "02_alexey_factory",
        "prompt": (
            "Pure black background #0D0D0D. "
            'Top: small gray text "Отзыв ученика". '
            'Center: bold white text: "Алексей.\nДиректор завода.\n60 человек в штате.\n\nНаписал программу\nуправления производством.\nБоты. Парсеры.\nExcel. PDF. 1С.\n\nВсё — через ИИ." '
            'Bottom: small orange italic: "«Люди не верят в ИИ.\nНе хотят думать на эту тему.»" '
            "Dark corporate aesthetic."
        ),
    },
    {
        "name": "03_marina_10sec",
        "prompt": (
            "Pure black background #0D0D0D. "
            'Large red #FF3B30 number centered: "10 секунд" '
            'Below in white: "Столько теперь занимает\nработа отдела продаж\nу Марины Вилюковой.\n\nРаньше — люди считали\nсметы руками по 2-3 дня.\n\nСейчас — нейросотрудники\nв WhatsApp. 24/7." '
            'Bottom small gray: "Строительный бизнес. 16 лет опыта. x25 к обороту." '
            "Minimalist, no decorations."
        ),
    },
    {
        "name": "04_9blocks",
        "prompt": (
            "Pure black background #0D0D0D. "
            'Top: bold white text "9 блоков. 1 поток." '
            'Center: list in white text, left-aligned with orange #FF9500 numbers: '
            '"1 — Инструментарий\n2 — Claude Code и агенты\n3 — Дизайн и GitHub\n'
            "4 — Wireframing и MCP\n5 — Мобильные приложения\n6 — Деплой и Docker\n"
            '7 — Маркетинг и AI-инфра\n8 — Skills и многоагентность\n9 — Автономные системы" '
            'Bottom: small gray: "От нуля до автономной AI-инфраструктуры." '
            "Clean, structured, no emojis."
        ),
    },
    {
        "name": "05_cta_final",
        "prompt": (
            "Dark background with subtle dark blue #0A1628 gradient. "
            'Center: bold white text: "16-й поток\nAI Vibecoding School\n\nНабор открыт." '
            'Below in orange #FF9500 bold: "Берём не всех.\nЛичное собеседование." '
            'Bottom: small white text: "Ссылка в описании канала." '
            "Professional, premium feel. No emojis."
        ),
    },
]


def generate_series(stories: list, output_dir: str):
    """Генерирует серию сторис."""
    total_cost = 0
    results = []

    for i, story in enumerate(stories):
        path = f"{output_dir}/{story['name']}.png"
        print(f"\n[{i+1}/{len(stories)}] Генерирую: {story['name']}...")

        result = generate_story_image(story["prompt"], path)
        total_cost += result.get("cost", 0)

        if result["success"]:
            print(f"  ✅ Сохранено: {result['path']} ({result['size_kb']} KB)")
        else:
            print(f"  ❌ Ошибка: {result.get('error')}")

        results.append(result)
        time.sleep(2)  # пауза между запросами

    print(f"\n{'='*50}")
    print(f"Всего: {len(results)} сторис")
    print(f"Успешно: {sum(1 for r in results if r.get('success'))}")
    print(f"Общая стоимость: ${total_cost:.4f}")
    return results


if __name__ == "__main__":
    day = sys.argv[1] if len(sys.argv) > 1 else "1"

    if day == "1":
        print("🔥 ГЕНЕРАЦИЯ: День 1 — Слом шаблона (8 апреля)")
        generate_series(STORIES_DAY1, str(Path.home() / "Workspace/Content/images/stories_april_8"))
    elif day == "2":
        print("🔥 ГЕНЕРАЦИЯ: День 2 — Люди внутри (9 апреля)")
        generate_series(STORIES_DAY2, str(Path.home() / "Workspace/Content/images/stories_april_9"))
    elif day == "all":
        print("🔥 ГЕНЕРАЦИЯ: Оба дня")
        generate_series(STORIES_DAY1, str(Path.home() / "Workspace/Content/images/stories_april_8"))
        print("\n" + "="*50 + "\n")
        generate_series(STORIES_DAY2, str(Path.home() / "Workspace/Content/images/stories_april_9"))
    else:
        print(f"Usage: python generate_stories.py [1|2|all]")
