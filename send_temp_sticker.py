import os
import sys
import glob

# Ensure CWD is in path to import visual_engine
sys.path.append(os.getcwd())
os.chdir(os.getcwd())

from visual_engine import process_and_send_telegram_sticker
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

artifact_dir = "/Users/geodza/.gemini/antigravity/brain/067abbe4-ae48-49fc-a4dc-428f9456aea9"
files = glob.glob(os.path.join(artifact_dir, "cyber_ninja*.png"))

if not files:
    print("[-] Image not found")
else:
    img_path = sorted(files)[-1]
    print(f"[*] Processing latest image: {img_path}")
    success = process_and_send_telegram_sticker(img_path, TOKEN, CHAT_ID)
    if success:
        print("[+] Sticker generated and sent!")
    else:
        print("[-] Failed to process or send")
