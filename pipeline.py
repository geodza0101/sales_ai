import os
import requests
import json
import time
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

# Ключи и настройки
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID")
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram_message(text: str):
    """Отправляет сообщение в Telegram (в личку или канал)."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("[-] Ошибка: Отсутствуют ключи Telegram в .env")
        return False
        
    print(f"[*] Отправка поста в Telegram (Chat ID: {TELEGRAM_CHAT_ID})...")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": False
    }
    
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        print("[+] Сообщение успешно отправлено в Telegram!")
        return True
    else:
        print(f"[-] Ошибка отправки Telegram: {response.text}")
        # Если HTML упал (из-за незакрытых тегов), пробуем отправить без разметки
        if "can't parse" in response.text.lower():
            print("[*] Попытка отправки без разметки HTML...")
            payload["parse_mode"] = ""
            resp2 = requests.post(url, json=payload)
            if resp2.status_code == 200:
                print("[+] Сообщение отправлено без HTML!")
                return True
        return False

def send_telegram_sticker(sticker_id_or_url: str):
    """Отправляет стикер или анимированный стикер в Telegram."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False
        
    print(f"[*] Отправка стикера в Telegram...")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendSticker"
    
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "sticker": sticker_id_or_url
    }
    
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        print("[+] Стикер успешно отправлен!")
        return True
    else:
        print(f"[-] Ошибка отправки стикера: {response.text}")
        return False

def send_telegram_audio(audio_path: str):
    """Отправляет голосовое сообщение (аудио) в Telegram."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False
        
    print(f"[*] Отправка аудио в Telegram...")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVoice"
    
    try:
        with open(audio_path, 'rb') as audio:
            files = {'voice': audio}
            data = {'chat_id': TELEGRAM_CHAT_ID}
            response = requests.post(url, data=data, files=files)
            if response.status_code == 200:
                print("[+] Голосовое сообщение успешно отправлено!")
                return True
            else:
                print(f"[-] Ошибка отправки аудио: {response.text}")
                return False
    except Exception as e:
        print(f"[-] Системная ошибка при отправке аудио: {e}")
        return False

def send_telegram_video(video_url: str):
    """Отправляет видео (по URL) в Telegram."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False
        
    print(f"[*] Отправка видео в Telegram...")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo"
    
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "video": video_url
    }
    
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        print("[+] Видео успешно отправлено!")
        return True
    else:
        print(f"[-] Ошибка отправки видео: {response.text}")
        return False

def generate_text_post(topic: str, post_format: str = "стандартный текст") -> str:
    """Генерирует пост через OpenRouter (например, Claude 3.5 Sonnet)."""
    print(f"[*] Генерируем текст поста на тему: {topic}...")
    
    # Читаем системный промпт (должен лежать рядом)
    try:
        with open("СИСТЕМНЫЙ_ПРОМПТ_ПРОГРЕВАТОРА.md", "r", encoding="utf-8") as f:
            system_prompt = f.read()
    except Exception as e:
        print("Ошибка чтения системного промпта. Убедитесь, что файл СИСТЕМНЫЙ_ПРОМПТ_ПРОГРЕВАТОРА.md существует.")
        return ""

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "anthropic/claude-3-7-sonnet", # Используем современную модель
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Сгенерируй мощный прогревающий пост.\n\nФОКУС: {topic}\nФОРМАТ: {post_format}\nВНИМАНИЕ: Используй ТОЛЬКО Telegram HTML-теги (<b>, <i>, <s>, <u>, <blockquote>, <tg-spoiler>, <code>). Никакого Markdown. Делай текст визуально динамичным!"}
        ]
    }
    
    response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
    if response.status_code == 200:
        content = response.json()["choices"][0]["message"]["content"]
        print("[+] Текст успешно сгенерирован!\n")
        return content
    else:
        print(f"[-] Ошибка OpenRouter: {response.text}")
        return ""

def synthesize_voice(text: str, output_path: str = "output_voice.mp3"):
    """Синтезирует аудио из текста с помощью ElevenLabs."""
    print(f"[*] Синтезируем голос (Voice ID: {ELEVENLABS_VOICE_ID})...")
    
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": ELEVENLABS_API_KEY
    }
    
    data = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }
    
    response = requests.post(url, json=data, headers=headers)
    if response.status_code == 200:
        with open(output_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    f.write(chunk)
        print(f"[+] Аудио успешно сохранено в {output_path}!\n")
    else:
        print(f"[-] Ошибка ElevenLabs: {response.text}")


def generate_video(prompt: str, image_url: str = None):
    """Генерирует видео через Replicate (например, Luma Ray)."""
    import replicate
    print("[*] Запуск генерации видео через Replicate (Luma Ray/Ray 2)...")
    
    # Настраиваем клиент, если токен есть в .env
    if not REPLICATE_API_TOKEN:
        print("[-] Ошибка: REPLICATE_API_TOKEN не найден в .env")
        return None
        
    os.environ["REPLICATE_API_TOKEN"] = REPLICATE_API_TOKEN
    
    try:
        input_args = {"prompt": prompt}
        if image_url:
             print("[*] Используем начальную картинку для генерации.")
             # Для некоторых моделей параметр называется image_url или start_image
             # input_args["image_url"] = image_url 
             
        # Запускаем генерацию (модель luma/ray как пример мощной видеогенерации)
        # Обратите внимание, что генерация может занимать несколько минут
        output = replicate.run(
            "luma/ray",
            input=input_args
        )
        print(f"[+] Видео успешно сгенерировано! URL: {output}")
        return output
    except Exception as e:
        print(f"[-] Ошибка генерации видео Replicate: {e}")
        return None


if __name__ == "__main__":
    print("=== AI Content Pipeline ===")
    
    reviews_plan = [
        {"name": "Александр (Производство)", "topic": "Ученик Александр Калинин. От сварщика до владельца производства. Цель: управлять 4 ИИ-агентами из любой точки мира. Преодолен страх 'Программирование - это магия'.", "format": "Кейс-трансформация (с использованием цитат > и стилизации под код python)"},
        {"name": "Марина Вилюкова (Серийный предприниматель)", "topic": "Ученица Марина Вилюкова. 16 лет в бизнесе. Внедрила ИИ, который квалифицирует лиды 24/7. Рост х25 (с 10 до 250 млн). Преодолен страх 'Бизнес - это боль и хаос'.", "format": "Разбор схемы масштабирования (используй древовидные структуры ├─)", "audio_script": "Привет. Знаешь, в чем главная ловушка бизнеса? Ты думаешь, что чтобы вырасти в 10 раз, нужно работать в 10 раз больше. Марина 16 лет строила бизнес руками. А потом внедрила агента квалификации лидов 24/7. Результат? Рост с 10 до 250 миллионов. Выдыхай. Тебе не нужно больше людей. Тебе нужна Система. Подробная схема под этим сообщением."},
        {"name": "Радомир (Разработчик)", "topic": "Ученик Радомир. Full-stack вайб-кодинг: от сайта до агента. Как кодеру перестать просто писать код и начать собирать системы.", "format": "Пост в стиле терминала программиста (строгий лог, блоки кода)"},
        {"name": "Сергей Авакян (Топ-100 WB)", "topic": "Ученик Сергей Авакян. Швейное производство и селлер WB. Как ИИ связывает заводы, логистику и маркетплейсы.", "format": "Кейс с прогресс-барами эффективности [████░░]", "video_prompt": "Cyberpunk factory conveyor belt, glowing neon threads weaving fabric at lightspeed, flowing marketplace data streams, neon cyan and magenta, 3D render, hyperrealistic, seamless loop"},
        {"name": "Марат (Маркетолог)", "topic": "Ученик Марат. В 33 года ушел из МВД в маркетинг. Делает анализ рынка за 1 час вместо недели, без манипуляций.", "format": "Короткий панч-пост со ||скрытым спойлером инсайта||"},
        {"name": "Лариса (Инженер-авиастроитель)", "topic": "Ученица Лариса. За недели собрала CRM и бота для консультаций. Доказательство того, что структурированное инженерное мышление важнее знания синтаксиса кода.", "format": "Пост-сравнение (До/После) со строгим подчеркиванием __главного__", "audio_script": "Многие боятся Вайбкодинга, думая, что тут нужен жесткий талант программиста. Это ложь. Нужна только логика. Лариса — авиастроитель. За пару недель она собрала CRM и бота-консультанта. Почему? Потому что инженерное системное мышление бьет знание синтаксиса Python. Вы уже умеете строить системы в своей голове. Осталось перенести их в ИИ-Агентов."},
        {"name": "Андрей (Водитель)", "topic": "Ученик Андрей. 42 года, водитель 3/1, учится ВАЙБКОДИНГУ по ночам, чтобы AI-трейдер зарабатывал для его 2 дочерей.", "format": "Мотивационный сторителлинг (много *курсива* для мыслей)"},
        {"name": "Гарик (Кардиохирург)", "topic": "Ученик Игорь (врач). Разрабатывает AI-диагностику для медицины. Врачи поймут, что ИИ изменит их профессию навсегда.", "format": "Холодный медицинский разбор проблемы (цинично, без воды)", "video_prompt": "Digital futuristic glowing human heart being scanned by neon data streams and medical AI lasers, 3D render, medical technology concept, high contrast, cyber glow"},
        {"name": "Ирина (ВЭД Китай)", "topic": "Ученица Ирина. Ввоз из Китая и таможня. Делает сложную тему автоматизированной с помощью нейросетей.", "format": "Пошаговый гайд (1, 2, 3) с **жирным** выделением неочевидного"},
        {"name": "Александр (Мебельный бизнес 650к)", "topic": "Ученик Александр. Владелец бизнеса, тащил на себе всё. Внедрил ИИ 'Алина', и бот закрыл заказов на 650 000 руб прямо во время учебы.", "format": "Агрессивный кейс-пруф (цифры, факты, скрытый текст)", "audio_script": "Пока вы наблюдали, наши архитекторы делали деньги. ИИ-бот Александра просто взял и закрыл мебельных заказов на 650 тысяч рублей прямо во время учебы своего создателя. Рынок разделился: одни создают автономные ИИ-отделы, другие — уходят в прошлое. Том открыл набор на 16 поток обучения. Зачисление только через личное собеседование в ЛС. Время пошло.", "video_prompt": "Dark hacker terminal screen with green glowing money numbers cascading like the matrix, morphing into a glowing neon button that says ACCESS GRANTED 16.0, sleek 3D render animation"}
    ]
    
    for i, plan in enumerate(reviews_plan, 1):
        print(f"\n[{i}/10] Обработка кейса: {plan['name']}")
        
        # 1. Генерация аудио-кружка (ElevenLabs)
        if "audio_script" in plan:
            print(f"[*] Генерируем аудио (ElevenLabs)...")
            audio_path = f"audio_post_{i}.mp3"
            synthesize_voice(plan["audio_script"], audio_path)
            send_telegram_audio(audio_path)
            time.sleep(3)
            
        # 2. Генерация видео-метафоры (Replicate)
        if "video_prompt" in plan:
            print(f"[*] Генерируем видео (Replicate/Luma)...")
            video_url = generate_video(plan["video_prompt"])
            if video_url:
                send_telegram_video(video_url)
            time.sleep(3)
        
        # 3. Генерация основного текстового поста (OpenRouter)
        post_text = generate_text_post(plan['topic'], post_format=plan['format'])
        if post_text:
            print("--- СГЕНЕРИРОВАННЫЙ ПОСТ ---")
            print(post_text)
            print("---------------------------\n")
            send_telegram_message(post_text)
            
        # Пауза, чтобы Telegram API не блокировал (Flood Control)
        time.sleep(5)
                
    print("[+] Пайплайн воронки из 10 постов полностью завершен!")
