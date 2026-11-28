
import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")

keyboard = [
    ["❤️ Get Likes"],
    ["👤 Submit UID", "📊 My Requests"],
    ["ℹ️ Help"]
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔥 Welcome to F LIKES PRO!\n\n"
        "Free Fire Likes Request Bot",
        reply_markup=ReplyKeyboardMarkup(
            keyboard, resize_keyboard=True
        )
    )

async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "👤 Submit UID" or text == "❤️ Get Likes":
        await update.message.reply_text(
            "Apni Free Fire Player UID bhejein:"
        )
        context.user_data["waiting_uid"] = True

    elif context.user_data.get("waiting_uid"):
        if text.isdigit():
            await update.message.reply_text(
                f"UID {text} receive ho gayi!\n"
                "Likes request abhi pending hai."
            )
            context.user_data["waiting_uid"] = False
        else:
            await update.message.reply_text(
                "Please sirf numeric UID bhejein."
            )

    elif text == "📊 My Requests":
        await update.message.reply_text(
            "Abhi koi request record nahi hai."
        )

    elif text == "ℹ️ Help":
        await update.message.reply_text(
            "F LIKES PRO Support 🔥"
        )

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, message)
    )
    app.run_polling()

if __name__ == "__main__":
    main()
  
