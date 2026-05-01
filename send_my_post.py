import os
from pipeline import send_telegram_message

post_path = "/Users/geodza/.gemini/antigravity/brain/067abbe4-ae48-49fc-a4dc-428f9456aea9/ПОСТ_1.md"
with open(post_path, "r", encoding="utf-8") as f:
    text = f.read()

# Clean up the marker at the top
text = text.replace("**[Текст]**\n\n", "").strip()

print("Sending post to Telegram...")
send_telegram_message(text)
print("Done!")
