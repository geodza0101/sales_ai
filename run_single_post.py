import sys
import time
import argparse
from pipeline import (
    generate_text_post, send_telegram_message, 
    synthesize_voice, send_telegram_audio,
    generate_video, send_telegram_video,
    TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
)
from visual_engine import process_and_send_telegram_sticker

reviews_plan = [
    {"name": "Александр (Производство)", "topic": "Ученик Александр Калинин. От сварщика до владельца производства. Цель: управлять 4 ИИ-агентами из любой точки мира. Преодолен страх 'Программирование - это магия'.", "format": "Кейс-трансформация (с использованием блокквотов, спойлеров и моноширинного шрифта для акцентов)", "sticker_path": "/Users/geodza/.gemini/antigravity/brain/067abbe4-ae48-49fc-a4dc-428f9456aea9/cyber_ninja_1774134765208.png"},
    {"name": "Марина Вилюкова (Серийный предприниматель)", "topic": "Ученица Марина Вилюкова. 16 лет в бизнесе. Внедрила ИИ, который квалифицирует лиды 24/7. Рост х25 (с 10 до 250 млн). Преодолен страх 'Бизнес - это боль и хаос'.", "format": "Разбор схемы масштабирования (используй древовидные структуры ├─)", "audio_script": "Привет. Знаешь, в чем главная ловушка бизнеса? Ты думаешь, что чтобы вырасти в 10 раз, нужно работать в 10 раз больше. Марина 16 лет строила бизнес руками. А потом внедрила агента квалификации лидов 24/7. Результат? Рост с 10 до 250 миллионов. Выдыхай. Тебе не нужно больше людей. Тебе нужна Система. Подробная схема под этим сообщением."},
    {"name": "Радомир (Разработчик)", "topic": "Ученик Радомир. Full-stack вайб-кодинг: от сайта до агента. Как кодеру перестать просто писать код и начать собирать системы.", "format": "Пост в стиле терминала программиста (строгий лог, блоки кода)"},
    {"name": "Сергей Авакян (Топ-100 WB)", "topic": "Ученик Сергей Авакян. Швейное производство и селлер WB. Как ИИ связывает заводы, логистику и маркетплейсы.", "format": "Кейс с прогресс-барами эффективности [████░░]", "video_prompt": "Cyberpunk factory conveyor belt, glowing neon threads weaving fabric at lightspeed, flowing marketplace data streams, neon cyan and magenta, 3D render, hyperrealistic, seamless loop"},
    {"name": "Марат (Маркетолог)", "topic": "Ученик Марат. В 33 года ушел из МВД в маркетинг. Делает анализ рынка за 1 час вместо недели, без манипуляций.", "format": "Короткий панч-пост со ||скрытым спойлером инсайта||"},
    {"name": "Лариса (Инженер-авиастроитель)", "topic": "Ученица Лариса. За недели собрала CRM и бота для консультаций. Доказательство того, что структурированное инженерное мышление важнее знания синтаксиса кода.", "format": "Пост-сравнение (До/После) со строгим подчеркиванием __главного__", "audio_script": "Многие боятся Вайбкодинга, думая, что тут нужен жесткий талант программиста. Это ложь. Нужна только логика. Лариса — авиастроитель. За пару недель она собрала CRM и бота-консультанта. Почему? Потому что инженерное системное мышление бьет знание синтаксиса Python. Вы уже умеете строить системы в своей голове. Осталось перенести их в ИИ-Агентов."},
    {"name": "Андрей (Водитель)", "topic": "Ученик Андрей. 42 года, водитель 3/1, учится ВАЙБКОДИНГУ по ночам, чтобы AI-трейдер зарабатывал для его 2 дочерей.", "format": "Мотивационный сторителлинг (много курсива для мыслей)"},
    {"name": "Гарик (Кардиохирург)", "topic": "Ученик Игорь (врач). Разрабатывает AI-диагностику для медицины. Врачи поймут, что ИИ изменит их профессию навсегда.", "format": "Холодный медицинский разбор проблемы (цинично, без воды)", "video_prompt": "Digital futuristic glowing human heart being scanned by neon data streams and medical AI lasers, 3D render, medical technology concept, high contrast, cyber glow"},
    {"name": "Ирина (ВЭД Китай)", "topic": "Ученица Ирина. Ввоз из Китая и таможня. Делает сложную тему автоматизированной с помощью нейросетей.", "format": "Пошаговый гайд (1, 2, 3) с жирным выделением неочевидного"},
    {"name": "Александр (Мебельный бизнес 650к)", "topic": "Ученик Александр. Владелец бизнеса, тащил на себе всё. Внедрил ИИ 'Алина', и бот закрыл заказов на 650 000 руб прямо во время учебы.", "format": "Агрессивный кейс-пруф (цифры, факты, скрытый текст)", "audio_script": "Пока вы наблюдали, наши архитекторы делали деньги. ИИ-бот Александра просто взял и закрыл мебельных заказов на 650 тысяч рублей прямо во время учебы своего создателя. Рынок разделился: одни создают автономные ИИ-отделы, другие — уходят в прошлое. Том открыл набор на 16 поток обучения. Зачисление только через личное собеседование в ЛС. Время пошло.", "video_prompt": "Dark hacker terminal screen with green glowing money numbers cascading like the matrix, morphing into a glowing neon button that says ACCESS GRANTED 16.0, sleek 3D render animation"}
]

def run_post(index: int):
    if index < 1 or index > len(reviews_plan):
        print(f"[-] Неверный индекс поста. Допустимо от 1 до {len(reviews_plan)}")
        return
        
    plan = reviews_plan[index - 1]
    print(f"\n[{index}/10] Обработка кейса: {plan['name']}")
    
    # Видео
    if "video_prompt" in plan:
        print(f"[*] Генерируем видео (Replicate/Luma)...")
        video_url = generate_video(plan["video_prompt"])
        if video_url:
            send_telegram_video(video_url)
        time.sleep(3)
        
    # Аудио
    if "audio_script" in plan:
        print(f"[*] Генерируем аудио (ElevenLabs)...")
        audio_path = f"audio_post_{index}.mp3"
        synthesize_voice(plan["audio_script"], audio_path)
        send_telegram_audio(audio_path)
        time.sleep(3)
        
    # Текст
    post_text = generate_text_post(plan['topic'], post_format=plan['format'])
    if post_text:
        print("--- СГЕНЕРИРОВАННЫЙ ПОСТ ---")
        print(post_text)
        print("---------------------------\n")
        send_telegram_message(post_text)
        
    # Стикер
    if "sticker_path" in plan:
        print(f"[*] Отправляем стикер...")
        process_and_send_telegram_sticker(plan["sticker_path"])
        
    print(f"[+] Пост {index} успешно отработан!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a specific marketing post from the funnel.")
    parser.add_argument("post_number", type=int, help="Post number to run (1-10)")
    args = parser.parse_args()
    
    run_post(args.post_number)
