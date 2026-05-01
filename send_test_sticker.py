import os
import glob
import requests
from PIL import Image, ImageDraw
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_sticker():
    artifact_dir = "/Users/geodza/.gemini/antigravity/brain/067abbe4-ae48-49fc-a4dc-428f9456aea9"
    search = os.path.join(artifact_dir, "vibecoder_sticker*.png")
    files = glob.glob(search)
    if not files:
        print("Image not found")
        return
        
    img_path = sorted(files)[-1]
    print(f"[*] Found image: {img_path}")
    
    try:
        img = Image.open(img_path).convert("RGBA")
    except Exception as e:
        print(f"Error opening image: {e}")
        return

    # 1. Круглая маска для удаления белых углов
    # Нейросеть сгенерировала круглый бейдж, вырезаем его ровно по кругу
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    # Отступ 5 пикселей, чтобы наверняка срезать белую кайму
    offset = 5
    draw.ellipse((offset, offset, img.size[0] - offset, img.size[1] - offset), fill=255)
    
    masked_img = Image.new("RGBA", img.size, (0, 0, 0, 0))
    masked_img.paste(img, (0, 0), mask)
        
    # 2. Ресайз до 512x512
    masked_img.thumbnail((512, 512), Image.Resampling.LANCZOS)
    
    # 3. Размещение на холсте 512x512
    new_img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    new_img.paste(masked_img, ((512 - masked_img.width) // 2, (512 - masked_img.height) // 2))
    
    webp_path = "temp_sticker_clean.webp"
    new_img.save(webp_path, "WEBP")
    print("[*] Converted to transparent WEBP sticker format")
    
    url = f"https://api.telegram.org/bot{TOKEN}/sendSticker"
    with open(webp_path, 'rb') as sticker_file:
        files = {'sticker': sticker_file}
        data = {'chat_id': CHAT_ID}
        resp = requests.post(url, data=data, files=files)
        if resp.status_code == 200:
            print("[+] Стикер успешно отправлен!")
        else:
            print("[-] Ошибка отправки стикера:", resp.text)

if __name__ == "__main__":
    send_sticker()
