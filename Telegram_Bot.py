import telebot
from elevenlabs import ElevenLabs
from pydub import AudioSegment
import os

# === Настройки ===
BOT_TOKEN = "7982141540:AAFzWnLWSRGd_nm-pqfJOH3fBSm1mYE33Sg"  # ← вставь сюда токен Telegram-бота
ELEVEN_API_KEY = "sk_b37cbb050b64fe7b7a0cce26f658532662ece9cf4d2f885f"  # ← вставь сюда API-ключ ElevenLabs

# Инициализация клиентов
bot = telebot.TeleBot(BOT_TOKEN)
client = ElevenLabs(api_key=ELEVEN_API_KEY)

# === Команда /start ===
@bot.message_handler(commands=['start'])
def start_message(message):
    bot.send_message(
        message.chat.id,
        "Привет! 🎙️ Я бот для создания озвучки через ElevenLabs.\n"
        "Отправь мне текст, и я превращу его в голос!"
    )

# === Обработка текста ===
@bot.message_handler(func=lambda message: True)
def handle_text(message):
    text = message.text.strip()
    if not text:
        bot.reply_to(message, "Пожалуйста, введи текст для озвучки.")
        return

    bot.send_message(message.chat.id, "Озвучиваю... 🔊")

    try:
        # === Генерация речи через ElevenLabs API ===
        response = client.text_to_speech.convert(
            voice_id="21m00Tcm4TlvDq8ikWAM",  # Rachel (можно заменить на другой голос)
            model_id="eleven_multilingual_v2",
            text=text
        )

        # === Сохраняем результат ===
        mp3_path = "voice.mp3"
        with open(mp3_path, "wb") as f:
            for chunk in response:
                f.write(chunk)

        # Проверяем, что файл действительно создан
        if not os.path.exists(mp3_path) or os.path.getsize(mp3_path) == 0:
            bot.reply_to(message, "Ошибка: не удалось создать озвучку. Проверь API-ключ ElevenLabs.")
            return

        # === Конвертируем MP3 → OGG для Telegram ===
        ogg_path = "voice.ogg"
        sound = AudioSegment.from_mp3(mp3_path)
        sound.export(ogg_path, format="ogg", codec="libopus")

        # === Отправляем аудиосообщение ===
        with open(ogg_path, "rb") as audio:
            bot.send_voice(message.chat.id, audio)

        # (опционально) удаляем временные файлы
        os.remove(mp3_path)
        os.remove(ogg_path)

    except Exception as e:
        bot.reply_to(message, f"Ошибка при создании озвучки 😞\n{e}")

# === Запуск бота ===
print("Бот запущен... Нажмите Ctrl+C, чтобы остановить.")
bot.polling(none_stop=True)