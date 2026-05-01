import requests
from PIL import Image, ImageDraw
import os

def process_and_send_telegram_sticker(img_path: str, token: str, chat_id: str) -> bool:
    """
    Принимает путь к сгенерированной квадратной картинке, 
    обрезает ее в круглый стикер с прозрачным фоном,
    ресайзит под стандарты Telegram (512x512) и отправляет.
    """
    try:
        img = Image.open(img_path).convert("RGBA")
    except Exception as e:
        print(f"[-] Ошибка открытия изображения: {e}")
        return False

    # 1. Круглая маска для удаления любого фона по углам
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    offset = 5  # срез 5 пикселей для идеального края
    draw.ellipse((offset, offset, img.size[0] - offset, img.size[1] - offset), fill=255)
    
    masked_img = Image.new("RGBA", img.size, (0, 0, 0, 0))
    masked_img.paste(img, (0, 0), mask)
        
    # 2. Ресайз до 512x512
    masked_img.thumbnail((512, 512), Image.Resampling.LANCZOS)
    
    # 3. Размещение на прозрачном холсте 512x512
    new_img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    new_img.paste(masked_img, ((512 - masked_img.width) // 2, (512 - masked_img.height) // 2))
    
    webp_path = "current_post_sticker.webp"
    new_img.save(webp_path, "WEBP")
    
    # 4. Отправка стикера
    url = f"https://api.telegram.org/bot{token}/sendSticker"
    try:
        with open(webp_path, 'rb') as sticker_file:
            files = {'sticker': sticker_file}
            data = {'chat_id': chat_id}
            resp = requests.post(url, data=data, files=files)
            if resp.status_code == 200:
                print("[+] Стикер успешно интегрирован и отправлен!")
                return True
            else:
                print(f"[-] Ошибка отправки Telegram стикера: {resp.text}")
                return False
    except Exception as e:
        print(f"[-] Системная ошибка при отправке: {e}")
        return False
