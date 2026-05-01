#!/usr/bin/env python3
"""
Генератор карусели для Instagram про ИИ-архитектора.
Берёт фото Георгия с рабочего стола, накладывает текст через Nano Banana 2.
Формат: 1080x1350 (4:5 portrait) для Instagram feed carousel.
"""

import base64
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

HOME = Path.home()
ENV_PATH = HOME / "Workspace/Dev/active/Отдел маркетинга/Agent контент завод/.env"
PHOTOS_DIR = HOME / "Desktop/фото"
OUT_DIR = HOME / "Workspace/Content/images/carousel_architector"
MODEL = "google/gemini-3.1-flash-image-preview"

# Слайды: (source_photo, headline_ru, subtext_ru, vibe)
SLIDES = [
    (
        "2026-04-17 20.00.59.jpg",
        "ПРИЛОЖЕНИЯ УМРУТ",
        "готов?",
        "dramatic cinematic opening, dark bottom gradient, massive all-caps white headline, subtle red accent",
    ),
    (
        "2026-04-17 20.02.06.jpg",
        "Следующие 1-2 года\nизменят ТЕБЯ лично",
        "если успеешь",
        "moody cinematic, dark gradient 40% bottom, bold white sans-serif, word ТЕБЯ highlighted in red/orange",
    ),
    (
        "2026-04-17 20.01.17.jpg",
        "Скачал ChatGPT.\nПоиграл. Забил.",
        "и живёшь как раньше",
        "minimalist, dark gradient bottom, crossed-out effect on last word, white bold text",
    ),
    (
        "2026-04-17 20.01.44.jpg",
        "Проблема\nне в лени",
        "никто не показал — ЧТО строить",
        "editorial magazine style, dark vignette, serif+sans combo, word ЧТО in bright orange accent",
    ),
    (
        "2026-04-17 20.00.54.jpg",
        "ЦИФРОВОЙ\nДВОЙНИК",
        "думает. как. ТЫ.",
        "bold cinematic, massive all-caps headline, dark gradient, periods between words emphasized",
    ),
    (
        "2026-04-17 20.01.09.jpg",
        "Созвоны.\nБухгалтерия.\nПродажи.",
        "всё — на нём",
        "clean minimalist list, white bold serif, dark left-side gradient",
    ),
    (
        "2026-04-17 20.00.59.jpg",
        "АРМИЯ\nСУБАГЕНТОВ",
        "каждый под задачу",
        "military dramatic, bold impact font, dark red accent line under headline",
    ),
    (
        "2026-04-17 20.01.44.jpg",
        "CRM. Планировщик.\nСчётчик калорий.",
        "НЕ НУЖНЫ",
        "strikethrough style on top lines, НЕ НУЖНЫ in huge red bold, dark bg",
    ),
    (
        "2026-04-17 20.02.17.jpg",
        "Я не всемогущий.\nТы превзойдёшь.",
        "клон строится под ТЕБЯ",
        "honest direct tone, clean white text on dark gradient, word ТЕБЯ highlighted orange",
    ),
    (
        "2026-04-17 20.01.23.jpg",
        "Книги. Психология.\nГенеалогия.\nЦифровой след.",
        "всё идёт в дело",
        "editorial list, elegant typography, gold accent under last word",
    ),
    (
        "2026-04-17 20.01.54.jpg",
        "MCP + ВАЙБКОДИНГ",
        "встройся в любую систему",
        "tech futuristic, glowing neon accent, dark background emphasized, mono-style subtext",
    ),
    (
        "2026-04-17 20.02.06.jpg",
        "Живая онлайн-разведка\n24/7",
        "агенты обновляют себя сами",
        "surveillance cinematic mood, bold headline, subtle scan-line texture, 24/7 in red",
    ),
    (
        "2026-04-17 20.00.59.jpg",
        "БЕЛЫЙ ПОЯС\nИИ-АРХИТЕКТОРА",
        "вход — здесь",
        "dramatic focus on the white belt in the photo, headline at top, subtle glow around belt",
    ),
    (
        "2026-04-17 20.02.33.jpg",
        "СИНГУЛЯРНОСТЬ\nКЛОНА",
        "система растёт вместе с тобой",
        "abstract epic mood, large all-caps headline with slight motion blur, bright accent line",
    ),
    (
        "2026-04-17 20.02.43.jpg",
        "Берём не всех.",
        "напиши в личку",
        "strong closing portrait, bold white headline, orange CTA underline under subtext",
    ),
]


def load_api_key() -> str:
    with open(ENV_PATH) as f:
        for line in f:
            if line.startswith("OPENROUTER_API_KEY="):
                return line.strip().split("=", 1)[1]
    raise RuntimeError("OPENROUTER_API_KEY not found")


def encode_image(path: Path) -> str:
    mime = "image/jpeg"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return f"data:{mime};base64,{b64}"


def build_prompt(headline: str, subtext: str, vibe: str) -> str:
    return (
        "Edit this photo into a premium Instagram carousel slide for a personal brand post about AI architecture. "
        "Output format: vertical portrait, 1080x1350 pixels, 4:5 aspect ratio. "
        "Preserve the person's face and pose — do not alter their appearance. "
        f"Visual style: {vibe}. "
        "Add a dark cinematic gradient overlay at the bottom 40% of the image for text legibility. "
        "Overlay these exact RUSSIAN text elements (render Cyrillic letters precisely, do not misspell): "
        f'Main headline (all caps where indicated, in multiple lines if \\n in text): "{headline}". '
        f'Supporting subtext below headline (smaller, lighter weight): "{subtext}". '
        "Typography: use a modern bold condensed sans-serif (like Bebas Neue, Oswald, or Anton) for the headline, "
        "clean sans-serif (Inter, Montserrat) for subtext. "
        "Color palette: primary WHITE for text, accent ORANGE (#FF6B35) or RED (#E63946) for highlighted words. "
        "Text must be CENTER-aligned or LEFT-aligned, placed in the lower third of the image, "
        "with comfortable padding from edges (80-100px). "
        "No logos, no watermarks, no extra text elements besides the headline and subtext. "
        "The final image must feel premium, editorial, powerful — like a Netflix poster or Apple ad."
    )


def generate_slide(idx: int, photo_file: str, headline: str, subtext: str, vibe: str, key: str) -> dict:
    photo_path = PHOTOS_DIR / photo_file
    if not photo_path.exists():
        return {"idx": idx, "success": False, "error": f"Photo not found: {photo_path}"}

    data_url = encode_image(photo_path)
    prompt = build_prompt(headline, subtext, vibe)

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            }
        ],
    }

    try:
        r = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json=payload,
            timeout=180,
        )
        data = r.json()
    except Exception as e:
        return {"idx": idx, "success": False, "error": f"Request failed: {e}"}

    msg = data.get("choices", [{}])[0].get("message", {})
    images = msg.get("images", [])
    cost = data.get("usage", {}).get("cost", 0)

    if not images:
        err = data.get("error") or data.get("choices", [{}])[0].get("finish_reason") or "No images"
        return {"idx": idx, "success": False, "error": str(err), "cost": cost}

    for img in images:
        if isinstance(img, dict) and img.get("type") == "image_url":
            url = img["image_url"]["url"]
            if url.startswith("data:"):
                b64_data = url.split(",", 1)[1]
                img_bytes = base64.b64decode(b64_data)
                out_path = OUT_DIR / f"{idx:02d}_slide.png"
                out_path.parent.mkdir(parents=True, exist_ok=True)
                with open(out_path, "wb") as f:
                    f.write(img_bytes)
                return {
                    "idx": idx,
                    "success": True,
                    "path": str(out_path),
                    "size_kb": len(img_bytes) // 1024,
                    "cost": cost,
                    "headline": headline,
                }
    return {"idx": idx, "success": False, "error": "Parse failure", "cost": cost}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    key = load_api_key()
    print(f"Generating {len(SLIDES)} slides → {OUT_DIR}")

    results = []
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = {
            pool.submit(generate_slide, i + 1, photo, h, s, v, key): i + 1
            for i, (photo, h, s, v) in enumerate(SLIDES)
        }
        for fut in as_completed(futures):
            res = fut.result()
            results.append(res)
            if res["success"]:
                print(f"  ✅ {res['idx']:02d}: {res['headline'][:40]:<40} ({res['size_kb']} KB, ${res.get('cost', 0):.4f})")
            else:
                print(f"  ❌ {res['idx']:02d}: {res.get('error', 'unknown')}")

    results.sort(key=lambda r: r["idx"])
    ok = sum(1 for r in results if r["success"])
    total_cost = sum(r.get("cost", 0) for r in results)
    print(f"\n✅ Done: {ok}/{len(SLIDES)} slides, total ${total_cost:.4f}")
    print(f"📁 Folder: {OUT_DIR}")
    return results


if __name__ == "__main__":
    main()
