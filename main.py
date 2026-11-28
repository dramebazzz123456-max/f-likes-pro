
import os
import sqlite3
from telegram import (
    Update,
    ReplyKeyboardMarkup,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
DB = "requests.db"

keyboard = [
    ["❤️ Get Likes"],
    ["👤 Submit UID", "📊 My Requests"],
    ["ℹ️ Help"],
]


def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                uid TEXT,
                status TEXT DEFAULT 'Pending'
            )
        """)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["waiting_uid"] = False

    await update.message.reply_text(
        "🔥 Welcome to F LIKES PRO!\n\n"
        "Free Fire Likes Request Bot\n\n"
        "Select an option below:",
        reply_markup=ReplyKeyboardMarkup(
            keyboard, resize_keyboard=True
        )
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Your Telegram ID: {update.effective_user.id}"
    )


async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user = update.effective_user

    if text == "❤️ Get Likes":
        await update.message.reply_text(
            "❤️ Likes request system is ready.\n"
            "Please submit your Free Fire UID.\n\n"
            "Note: Actual likes delivery requires an "
            "authorized API."
        )

    elif text == "👤 Submit UID":
        context.user_data["waiting_uid"] = True
        await update.message.reply_text(
            "Please enter your Free Fire numeric UID:"
        )

    elif context.user_data.get("waiting_uid"):
        if not text.isdigit() or not 5 <= len(text) <= 20:
            await update.message.reply_text(
                "Please enter a valid numeric UID."
            )
            return

        with sqlite3.connect(DB) as con:
            cur = con.execute(
                "INSERT INTO requests (user_id, uid) VALUES (?, ?)",
                (user.id, text)
            )
            request_id = cur.lastrowid

        context.user_data["waiting_uid"] = False

        await update.message.reply_text(
            f"✅ Request submitted!\n"
            f"Request ID: #{request_id}\n"
            f"UID: {text}\n"
            f"Status: Pending"
        )

        if ADMIN_ID:
            buttons = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "✅ Approve",
                        callback_data=f"approve_{request_id}"
                    ),
                    InlineKeyboardButton(
                        "❌ Reject",
                        callback_data=f"reject_{request_id}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🎁 Mark Delivered",
                        callback_data=f"delivered_{request_id}"
                    )
                ]
            ])

            try:
                await context.bot.send_message(
                    ADMIN_ID,
                    f"📩 New Likes Request\n\n"
                    f"Request: #{request_id}\n"
                    f"User: {user.id}\n"
                    f"UID: {text}\n"
                    f"Status: Pending",
                    reply_markup=buttons
                )
            except Exception:
                pass

    elif text == "📊 My Requests":
        with sqlite3.connect(DB) as con:
            rows = con.execute(
                "SELECT id, uid, status FROM requests "
                "WHERE user_id=? ORDER BY id DESC LIMIT 10",
                (user.id,)
            ).fetchall()

        if not rows:
            await update.message.reply_text(
                "You have no requests yet."
            )
            return

        result = "📊 Your Requests:\n\n"
        for rid, uid, status in rows:
            result += (
                f"Request #{rid}\n"
                f"UID: {uid}\n"
                f"Status: {status}\n\n"
            )

        await update.message.reply_text(result)

    elif text == "ℹ️ Help":
        await update.message.reply_text(
            "ℹ️ F LIKES PRO Help\n\n"
            "1. Select Submit UID.\n"
            "2. Enter your numeric Free Fire UID.\n"
            "3. Your request will be recorded.\n"
            "4. Check status in My Requests.\n\n"
            "Actual likes delivery requires an authorized API."
        )

    else:
        await update.message.reply_text(
            "Please select an option from the menu."
        )


async def admin_action(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query

    if query.from_user.id != ADMIN_ID or not ADMIN_ID:
        await query.answer("Not authorized!", show_alert=True)
        return

    await query.answer()

    action, rid = query.data.split("_")
    rid = int(rid)

    statuses = {
        "approve": ("Approved", "Your request was approved."),
        "reject": ("Rejected", "Your request was rejected."),
        "delivered": (
            "Delivered",
            "Your request was marked as delivered by admin."
        )
    }

    status, notification = statuses[action]

    with sqlite3.connect(DB) as con:
        row = con.execute(
            "SELECT user_id, status FROM requests WHERE id=?",
            (rid,)
        ).fetchone()

        if not row:
            await query.message.reply_text("Request not found.")
            return

        user_id, old_status = row

        if action == "delivered" and old_status != "Approved":
            await query.message.reply_text(
                "Approve the request before marking it delivered."
            )
            return

        con.execute(
            "UPDATE requests SET status=? WHERE id=?",
            (status, rid)
        )

    await query.message.reply_text(
        f"Request #{rid}: {status}"
    )

    try:
        await context.bot.send_message(
            user_id,
            f"📢 Request #{rid}\n\n{notification}"
        )
    except Exception:
        pass


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is missing!")

    init_db()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CallbackQueryHandler(admin_action))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, message)
    )

    print("F LIKES PRO Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
    
import os
import sqlite3
from telegram import (
    Update,
    ReplyKeyboardMarkup,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
DB = "requests.db"

keyboard = [
    ["❤️ Get Likes"],
    ["👤 Submit UID", "📊 My Requests"],
    ["ℹ️ Help"],
]


def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                uid TEXT,
                status TEXT DEFAULT 'Pending'
            )
        """)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["waiting_uid"] = False

    await update.message.reply_text(
        "🔥 Welcome to F LIKES PRO!\n\n"
        "Free Fire Likes Request Bot\n\n"
        "Select an option below:",
        reply_markup=ReplyKeyboardMarkup(
            keyboard, resize_keyboard=True
        )
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Your Telegram ID: {update.effective_user.id}"
    )


async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user = update.effective_user

    if text == "❤️ Get Likes":
        await update.message.reply_text(
            "❤️ Likes request system is ready.\n"
            "Please submit your Free Fire UID.\n\n"
            "Note: Actual likes delivery requires an "
            "authorized API."
        )

    elif text == "👤 Submit UID":
        context.user_data["waiting_uid"] = True
        await update.message.reply_text(
            "Please enter your Free Fire numeric UID:"
        )

    elif context.user_data.get("waiting_uid"):
        if not text.isdigit() or not 5 <= len(text) <= 20:
            await update.message.reply_text(
                "Please enter a valid numeric UID."
            )
            return

        with sqlite3.connect(DB) as con:
            cur = con.execute(
                "INSERT INTO requests (user_id, uid) VALUES (?, ?)",
                (user.id, text)
            )
            request_id = cur.lastrowid

        context.user_data["waiting_uid"] = False

        await update.message.reply_text(
            f"✅ Request submitted!\n"
            f"Request ID: #{request_id}\n"
            f"UID: {text}\n"
            f"Status: Pending"
        )

        if ADMIN_ID:
            buttons = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "✅ Approve",
                        callback_data=f"approve_{request_id}"
                    ),
                    InlineKeyboardButton(
                        "❌ Reject",
                        callback_data=f"reject_{request_id}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🎁 Mark Delivered",
                        callback_data=f"delivered_{request_id}"
                    )
                ]
            ])

            try:
                await context.bot.send_message(
                    ADMIN_ID,
                    f"📩 New Likes Request\n\n"
                    f"Request: #{request_id}\n"
                    f"User: {user.id}\n"
                    f"UID: {text}\n"
                    f"Status: Pending",
                    reply_markup=buttons
                )
            except Exception:
                pass

    elif text == "📊 My Requests":
        with sqlite3.connect(DB) as con:
            rows = con.execute(
                "SELECT id, uid, status FROM requests "
                "WHERE user_id=? ORDER BY id DESC LIMIT 10",
                (user.id,)
            ).fetchall()

        if not rows:
            await update.message.reply_text(
                "You have no requests yet."
            )
            return

        result = "📊 Your Requests:\n\n"
        for rid, uid, status in rows:
            result += (
                f"Request #{rid}\n"
                f"UID: {uid}\n"
                f"Status: {status}\n\n"
            )

        await update.message.reply_text(result)

    elif text == "ℹ️ Help":
        await update.message.reply_text(
            "ℹ️ F LIKES PRO Help\n\n"
            "1. Select Submit UID.\n"
            "2. Enter your numeric Free Fire UID.\n"
            "3. Your request will be recorded.\n"
            "4. Check status in My Requests.\n\n"
            "Actual likes delivery requires an authorized API."
        )

    else:
        await update.message.reply_text(
            "Please select an option from the menu."
        )


async def admin_action(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query

    if query.from_user.id != ADMIN_ID or not ADMIN_ID:
        await query.answer("Not authorized!", show_alert=True)
        return

    await query.answer()

    action, rid = query.data.split("_")
    rid = int(rid)

    statuses = {
        "approve": ("Approved", "Your request was approved."),
        "reject": ("Rejected", "Your request was rejected."),
        "delivered": (
            "Delivered",
            "Your request was marked as delivered by admin."
        )
    }

    status, notification = statuses[action]

    with sqlite3.connect(DB) as con:
        row = con.execute(
            "SELECT user_id, status FROM requests WHERE id=?",
            (rid,)
        ).fetchone()

        if not row:
            await query.message.reply_text("Request not found.")
            return

        user_id, old_status = row

        if action == "delivered" and old_status != "Approved":
            await query.message.reply_text(
                "Approve the request before marking it delivered."
            )
            return

        con.execute(
            "UPDATE requests SET status=? WHERE id=?",
            (status, rid)
        )

    await query.message.reply_text(
        f"Request #{rid}: {status}"
    )

    try:
        await context.bot.send_message(
            user_id,
            f"📢 Request #{rid}\n\n{notification}"
        )
    except Exception:
        pass


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is missing!")

    init_db()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CallbackQueryHandler(admin_action))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, message)
    )

    print("F LIKES PRO Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
    
