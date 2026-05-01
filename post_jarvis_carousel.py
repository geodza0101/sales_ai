#!/usr/bin/env python3
"""Публикация карусели «Джарвис · Отчёт за 14 дней» в Instagram через Postmypost."""
import json, sys, time, urllib.request, urllib.parse, os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

POSTMYPOST_API = "https://api.postmypost.io/v4.1"
POSTMYPOST_TOKEN = "a77_sRXR_4t-xbY1VOyVdv73XDT8zFtx"
POSTMYPOST_PROJECT_ID = 337125
INSTAGRAM_ACCOUNT_ID = 2109553

HEADERS = {
    "Authorization": f"Bearer {POSTMYPOST_TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

SLIDES_DIR = Path.home() / "Workspace/Content/images/jarvis_dalle"

CAPTION = """🤖 ОТЧЁТ ЗА 14 ДНЕЙ · ДЖАРВИС НА СВЯЗИ

Босс, период 12-26 апреля. Сводка по фронтам.

Пока человек жил — снимал ролики, тренировался, спал — AI-команда работала параллельно. Ниже отчитываюсь по отделам.

▸ 14 продуктов запущено
▸ 6 ботов в проде
▸ 3 лендинга
▸ 43 AI-агента (37 перезапущено)
▸ 13 видео-аватара через HeyGen
▸ 8+ юридических контрактов

⸻

ОТДЕЛ ПРОДАЖ
2 426 сообщений · 512 уникальных клиентов · 221 сделка автоматом в CRM. Конверсия 43 %, uptime 98.4 %. Бот сам определяет горячесть, ставит стикеры, кладёт в нужный этап.

ОТДЕЛ МЕДИА
417 834 просмотра · 220 992 охвата · 7 487 подписчиков. Reels делает 95.7 % трафика. Топ-видео — 218 000.

ОБУЧЕНИЕ
3 школы запущены параллельно. Без копирайтера, без дизайнера. Программа в 31 модуль написана нейросетью.

КОНТЕНТ-ЗАВОД
13 видео с аватаром через HeyGen. Голос свой, движения свои, кадра нет. Производственный цикл — 25 минут на ролик.

DEPLOY
Воронка с нуля развёрнута за 4 часа. Следующая — за 40 минут. 43 статьи через Telegraph + 12 Python-скриптов.

ЮРИДИКА
8+ контрактов под подпись. Типовые шаблоны + генератор PDF на Python. Новый клиент — договор готов за 60 секунд.

⸻

Хочешь такую же команду под свой бизнес? Два пути:

▸ Мини-курс «AI Vibecoding» · 4 900 ₽
   3 урока за вечер. Соберёшь первого агента.
   ai-infrastructura.ru

▸ 17 поток «AI-Инженер» · 49 000 ₽ до 20 мая
   Старт 1 июня. Полная многоагентная система под бизнес.
   aiengineer-17.ru

🔗 Ссылки в шапке профиля.

#AIинфраструктура #vibecoding #многоагентныесистемы #цифровойдвойник #AIагенты"""


def upload_image(path: Path) -> int:
    size = path.stat().st_size
    r = requests.post(
        f"{POSTMYPOST_API}/upload/init",
        headers=HEADERS,
        json={"project_id": POSTMYPOST_PROJECT_ID, "name": path.name, "size": size},
        timeout=30,
    )
    r.raise_for_status()
    data = r.json()
    upload_id = data["id"]
    action_url = data["action"]
    fields = {f["key"]: f["value"] for f in data["fields"]}

    with open(path, "rb") as f:
        up = requests.post(
            action_url,
            data=fields,
            files={"file": (path.name, f, "image/png")},
            timeout=180,
        )
    if up.status_code not in (200, 201, 204):
        raise RuntimeError(f"S3 upload {path.name}: HTTP {up.status_code}")

    requests.post(
        f"{POSTMYPOST_API}/upload/complete?id={upload_id}", headers=HEADERS, timeout=30
    )

    for _ in range(60):
        time.sleep(2)
        s = requests.get(
            f"{POSTMYPOST_API}/upload/status?id={upload_id}", headers=HEADERS, timeout=10
        )
        sd = s.json()
        if sd.get("file_id"):
            return sd["file_id"]
        if sd.get("error") or sd.get("status") == "error":
            raise RuntimeError(f"Upload status error: {sd}")
    raise RuntimeError(f"Upload timeout for {path.name}")


def upload_with_idx(idx: int, path: Path):
    try:
        return (idx, upload_image(path), None)
    except Exception as e:
        return (idx, None, str(e))


def notify_admin(text):
    """Уведомить Георгия в личку."""
    env = {}
    for line in (Path.home() / "Workspace/Dev/active/claude-code-telegram/.env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            env[k] = v
    TOKEN = env["TELEGRAM_BOT_TOKEN"]
    CHAT_ID = env["ALLOWED_USERS"].split(",")[0]
    data = urllib.parse.urlencode({
        "chat_id": CHAT_ID, "text": text, "parse_mode": "HTML",
        "disable_web_page_preview": "false",
    }).encode()
    try:
        urllib.request.urlopen(
            urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data),
            timeout=15,
        )
    except Exception:
        pass


def main():
    slides = sorted(SLIDES_DIR.glob("*_jarvis.png"))
    print(f"Found {len(slides)} slides")
    if len(slides) == 0:
        sys.exit("No slides")

    print(f"Caption: {len(CAPTION)} chars")
    print("Uploading 10 slides (parallel, 4 workers)...")
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda args: upload_with_idx(*args), enumerate(slides)))

    results.sort(key=lambda r: r[0])
    failed = [r for r in results if r[1] is None]
    if failed:
        for idx, _, err in failed:
            print(f"  ❌ slide {idx+1}: {err}")
        sys.exit("Upload failures — aborting")

    file_ids = [r[1] for r in results]
    for idx, fid, _ in results:
        print(f"  ✅ slide {idx+1:02d} → file_id={fid}")
    print(f"Upload done in {time.time()-t0:.1f}s")

    msk = timezone(timedelta(hours=3))
    post_at = (datetime.now(msk) + timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%S+03:00")

    body = {
        "project_id": POSTMYPOST_PROJECT_ID,
        "post_at": post_at,
        "account_ids": [INSTAGRAM_ACCOUNT_ID],
        "publication_status": 5,
        "details": [
            {
                "publication_type": 1,
                "content": CAPTION[:2200],
                "title": CAPTION[:100],
                "file_ids": file_ids,
                "instagram_share_to_feed": True,
            }
        ],
    }

    print(f"\nCreating publication at {post_at}...")
    r = requests.post(f"{POSTMYPOST_API}/publications", headers=HEADERS, json=body, timeout=30)
    pub = r.json()
    if r.status_code not in (200, 201):
        print(json.dumps(pub, ensure_ascii=False, indent=2))
        sys.exit(f"Publication failed: HTTP {r.status_code}")

    pub_id = pub.get("id")
    print(f"✅ Publication created: id={pub_id}")
    print("⏳ Waiting for Instagram publish (up to 5 min)...")

    notify_admin(f"📤 <b>Карусель отправлена в Postmypost</b>\n\n10 слайдов · публикация id={pub_id}\nЖду фактической публикации в Instagram (1-5 мин)...")

    start = time.time()
    final = pub
    while time.time() - start < 300:
        time.sleep(15)
        s = requests.get(f"{POSTMYPOST_API}/publications/{pub_id}", headers=HEADERS, timeout=15)
        final = s.json()
        posts = final.get("posts", [])
        if not posts:
            print(f"  status: no posts yet ({int(time.time()-start)}s)")
            continue
        post = posts[0]
        ps = post.get("post_status", 0)
        url = post.get("url", "")
        print(f"  post_status={ps} url={url}")
        if ps == 1:
            print(f"\n✅ PUBLISHED: {url}")
            notify_admin(f"✅ <b>Карусель опубликована в Instagram</b>\n\n🔗 {url}\n\nКомплект: 10 слайдов кибер-дашборда + caption с двумя ссылками (мини-курс + 17 поток).")
            return url
        if ps == 3:
            err = post.get("error", "unknown")
            print(f"\n❌ PUBLISH ERROR: {err}")
            notify_admin(f"❌ <b>Ошибка публикации в Instagram</b>\n\n{err}")
            sys.exit(1)

    print("\n⏰ Timeout — проверь Postmypost dashboard")
    notify_admin("⏰ <b>Таймаут публикации</b>\n\nПроверь Postmypost dashboard вручную")


if __name__ == "__main__":
    main()
