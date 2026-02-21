import os
import json
from dotenv import load_dotenv
import google.generativeai as genai
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

load_dotenv()

BOT_TOKEN = os.getenv("8221347866:AAGMWl5t0fHOk-m9xdIfkP8eqXFi2_jUxSU")
GEMINI_API = os.getenv("AIzaSyCkmDC-ZF9R1qs6EYrs3gQ0eUkE5cF5DRY")
ADMIN_CHANNEL = os.getenv("https://t.me/kapil_editor_apks")

genai.configure(api_key=GEMINI_API)
model = genai.GenerativeModel("gemini-1.5-flash")

USERS_FILE = "users.json"

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return []

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    users = load_users()
    if user_id not in users:
        users.append(user_id)
        save_users(users)

    await update.message.reply_text(
        "🚨 Welcome to Sarkari Alert AI 🇮🇳\n\nनई सरकारी नौकरी अपडेट पाने के लिए जुड़े रहें!"
    )

async def handle_channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.channel_post:
        return

    chat = update.channel_post.chat
    if chat.username != ADMIN_CHANNEL:
        return

    raw_text = update.channel_post.text
    if not raw_text:
        return

    try:
        prompt = f"""
        इस सरकारी नौकरी सूचना को पढ़कर सुंदर format में लिखो:

        - विभाग
        - पद नाम
        - योग्यता
        - आयु सीमा
        - हाइट (अगर हो)
        - सैलरी
        - अंतिम तिथि
        - Apply Link

        Data:
        {raw_text}
        """

        response = model.generate_content(prompt)
        formatted_text = response.text

    except Exception as e:
        formatted_text = f"⚠ AI Error: {e}"

    users = load_users()
    for user in users:
        try:
            await context.bot.send_message(chat_id=user, text=formatted_text)
        except:
            pass

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ChatType.CHANNEL, handle_channel_post))

    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()