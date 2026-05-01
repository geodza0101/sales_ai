import os
import time
import requests
from pipeline import send_telegram_message, synthesize_voice, send_telegram_audio, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

def send_local_photo(photo_path, caption=""):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    with open(photo_path, 'rb') as f:
        files = {'photo': f}
        data = {'chat_id': TELEGRAM_CHAT_ID, 'caption': caption, 'parse_mode': 'HTML'}
        resp = requests.post(url, data=data, files=files)
        if resp.status_code != 200:
            print(f"Failed to send photo: {resp.text}")
        return resp.status_code == 200

artifacts_dir = "/Users/geodza/.gemini/antigravity/brain/067abbe4-ae48-49fc-a4dc-428f9456aea9"

def read_post(name):
    with open(os.path.join(artifacts_dir, name), "r", encoding="utf-8") as f:
        text = f.read()
    # remove the header markers
    for marker in ["**[Текст]**\n\n", "<b>[Текст]</b>\n\n", "<b>[Текст + Ссылка]</b>\n\n", "<b>[Текст + Приложенная Схема]</b>\n\n"]:
        text = text.replace(marker, "")
    return text.strip()

print("Sending Post 2...")
send_telegram_message(read_post("ПОСТ_2.md"))
time.sleep(3)

print("Sending Post 3...")
send_telegram_message(read_post("ПОСТ_3.md"))
time.sleep(1)
photo_path = os.path.join(artifacts_dir, "media__1774127426568.png")
if os.path.exists(photo_path):
    print("Sending Schema Photo...")
    send_local_photo(photo_path)
time.sleep(3)

print("Sending Sticker (as photo)...")
sticker_path = os.path.join(artifacts_dir, "vibecoder_sticker_1774134556981.png")
if os.path.exists(sticker_path):
    send_local_photo(sticker_path)
time.sleep(3)

print("Sending Post 4...")
send_telegram_message(read_post("ПОСТ_4.md"))
time.sleep(3)

print("Sending Post 5...")
send_telegram_message(read_post("ПОСТ_5.md"))
time.sleep(3)

print("Sending Post 6 (Audio)...")
voice_text = "Слушайте, я постоянно читаю ваши комментарии и сообщения. И там прослеживается один и тот же паттерн. Самое частое возражение звучит так: «Ну окей, ИИ-сотрудники — это круто. А где брать идеи для этих агентов? Где брать клиентов? И откуда вообще брать деньги?» Знаете... Александр, один из наших учеников, у которого свой оффлайн мебельный бизнес, думал точно так же. Он пришел с мыслью, что ИИ — это где-то там, у айтишников в кремниевой долине, а у него тут цех, опилки и суровые клиенты, которым нужны шкафы. И знаете, что он сделал после погружения в вайбкодинг? Он не стал писать сложный код. Он просто собрал ИИ-двойника продавана. Агента, который знает абсолютно весь каталог мебели, все размеры, все материалы. И теперь этот агент круглосуточно, без перерывов на обед и сон, закрывает сделки в WhatsApp. В реальности. Без участия самого Александра. Поймите одну вещь. Проблема вообще не в отсутствии идей или денег. Технологии уже здесь. Ваша единственная настоящая преграда сейчас — это узость мышления. Это привычка думать категориями «как это сложно сделать руками», вместо правильного вопроса: «какому нашему ИИ-агенту это поручить?». Отмазки про долгие годы учебы больше не работают. Всё, что вас сейчас отделяет от результата — это одно простое решение: начать мыслить как создатель систем."

audio_file = os.path.join(artifacts_dir, "post_6_audio.mp3")
print("Synthesizing voice via ElevenLabs...")
synthesize_voice(voice_text, audio_file)
print("Sending audio to Telegram...")
send_telegram_audio(audio_file)
time.sleep(2)
caption = "<b>Голосовой подкаст:</b> <i>Дилемма \"Где брать идеи и деньги?\". Разбираем кейс сурового мебельного бизнеса.</i> 🎧"
send_telegram_message(caption)

print("Done publishing the funnel!")
