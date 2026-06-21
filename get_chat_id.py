import os

from dotenv import load_dotenv
import telebot

load_dotenv()
TOKEN=os.getenv('TELEGRAM_API_TOKEN')
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['get_id'])
def answer(message):
    chat_id = message.chat.id
    thread_id = message.message_thread_id
    bot.reply_to(message,
        f"💬 chat_id: <code>{chat_id}</code>\n"
        f"🧵 thread_id: <code>{thread_id}</code>",
        parse_mode='HTML')
    print(f"chat_id: {chat_id}, thread_id: {thread_id}")

bot.infinity_polling()