import os
import requests
from dotenv import load_dotenv

load_dotenv()

def send_telegram_message(text):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    
    if not token or not chat_id:
        print("Ошибка: Токен бота или ID чата не найдены в .env файле.")
        return False
        
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        print("[+] Сообщение успешно отправлено в Telegram!")
        return True
    except requests.exceptions.RequestException as e:
        print(f"[-] Ошибка при отправке сообщения: {e}")
        try:
            print(f"[-] Ответ сервера: {response.text}")
        except:
            pass
        return False

post_text = """<b>Привет.</b>

<i>Если ты здесь, значит, ты уже чувствуешь: алгоритмы и правила игры меняются слишком быстро.</i> То, что работало в 2023 году — <s>бесконечные курсы, ручной код, попытки всё контролировать</s> — больше <u>не дает ожидаемого результата</u>.

И это абсолютно нормально. Мир действительно сошел с ума, и я понимаю твое желание найти твердую точку опоры.

Поэтому давай сразу к делу. Я собрал здесь тех, кто готов перестать играть по старым правилам.

<blockquote>Пока одни ждут стабильности, единицы строят <b>локальные ИИ-департаменты</b>. Системы, которые работают автономно, не зависят от облаков и закрывают &gt;90% рутины на домашних компьютерах.</blockquote>

Это <i>Вайбкодинг</i>. Мы больше не пишем код руками. Мы — Архитекторы. Мы управляем армиями агентов.

В следующих постах я шаг за шагом покажу тебе, как физически выглядят такие ИИ-отделы и почему предприниматели собирают их быстрее, чем сеньор-разработчики.

<code>[■■■■■■■□□□] Загрузка новой реальности... 70%</code>

Без агентов = однозначно пздц.
С ИИ-агентами у тебя есть все шансы забрать свой рынок. 

<tg-spoiler>Рынок не прощает медлительных.</tg-spoiler>

Устраивайся поудобнее. Наблюдай. Всё только начинается..."""

if __name__ == "__main__":
    send_telegram_message(post_text)
