#!/usr/bin/env python3
"""Post carousel of 15 images to Instagram via Postmypost."""

import json
import sys
import time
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

SLIDES_DIR = Path.home() / "Workspace/Content/images/carousel_architector"
CAPTION_PATH = Path(__file__).parent / "carousel_caption.txt"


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
        raise RuntimeError(f"S3 upload {path.name}: HTTP {up.status_code} {up.text[:200]}")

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
            raise RuntimeError(f"Upload status error for {path.name}: {sd}")

    raise RuntimeError(f"Upload timeout for {path.name}")


def upload_with_idx(idx: int, path: Path):
    try:
        fid = upload_image(path)
        return (idx, fid, None)
    except Exception as e:
        return (idx, None, str(e))


def main():
    slides = sorted(SLIDES_DIR.glob("*_slide.png"))
    print(f"Found {len(slides)} slides")
    if len(slides) == 0:
        sys.exit("No slides found")

    caption = CAPTION_PATH.read_text().strip() if CAPTION_PATH.exists() else ""
    if not caption:
        sys.exit("Caption empty — write carousel_caption.txt first")
    print(f"Caption: {len(caption)} chars")

    print("Uploading 15 slides (parallel, 4 workers)...")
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
                "content": caption[:2200],
                "title": caption[:100],
                "file_ids": file_ids,
                "instagram_share_to_feed": True,
            }
        ],
    }

    print(f"\nCreating publication at {post_at}...")
    r = requests.post(
        f"{POSTMYPOST_API}/publications", headers=HEADERS, json=body, timeout=30
    )
    pub = r.json()
    if r.status_code not in (200, 201):
        print(json.dumps(pub, ensure_ascii=False, indent=2))
        sys.exit(f"Publication failed: HTTP {r.status_code}")

    pub_id = pub.get("id")
    print(f"✅ Publication created: id={pub_id}")
    print("⏳ Waiting for Instagram publish (up to 5 min)...")

    start = time.time()
    final = pub
    while time.time() - start < 300:
        time.sleep(15)
        s = requests.get(
            f"{POSTMYPOST_API}/publications/{pub_id}", headers=HEADERS, timeout=15
        )
        final = s.json()
        posts = final.get("posts", [])
        if not posts:
            print(f"  status: no posts yet ({int(time.time()-start)}s)")
            continue
        post = posts[0]
        ps = post.get("post_status", 0)
        print(f"  post_status={ps} url={post.get('url','')}")
        if ps == 1:
            print(f"\n✅ PUBLISHED: {post.get('url')}")
            return post.get("url")
        if ps == 3:
            print(f"\n❌ PUBLISH ERROR: {post.get('error', 'unknown')}")
            sys.exit(1)

    print("\n⏰ Timeout waiting for publish — check Postmypost dashboard")
    print(json.dumps(final, ensure_ascii=False, indent=2)[:500])


if __name__ == "__main__":
    main()
