import os
import json
import logging
import requests
import asyncio
from pathlib import Path
from dotenv import load_dotenv

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# === Configuration ===
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
REQUIRED_CHANNEL = os.getenv("REQUIRED_CHANNEL", "")
OWNER_IDS = set(map(int, os.getenv("OWNER_IDS", "0").split(",")))
WELCOME_VIDEO_URL = os.getenv("WELCOME_VIDEO_URL", "")

BASE_DIR = Path(__file__).parent
STATS_FILE = BASE_DIR / "stats.json"
USERS_FILE = BASE_DIR / "users.json"

# Initialize persistence
if not STATS_FILE.exists():
    STATS = {"totalGenerated": 0, "totalDeleted": 0}
    STATS_FILE.write_text(json.dumps(STATS, indent=2))
else:
    STATS = json.loads(STATS_FILE.read_text())

if not USERS_FILE.exists():
    USERS = {}
else:
    USERS = json.loads(USERS_FILE.read_text())

# In-memory sessions
user_sessions: dict[int, dict] = {}

# Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

def sanitize(text: str) -> str:
    return (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def save_stats():
    STATS_FILE.write_text(json.dumps(STATS, indent=2))

def save_users():
    USERS_FILE.write_text(json.dumps(USERS, indent=2))

# === Welcome Message ===
async def send_welcome(update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📧 New Temp Mail", callback_data="NEW")],
        [InlineKeyboardButton("📥 Inbox", callback_data="INBOX")],
        [InlineKeyboardButton("📊 Stats", callback_data="STATS")],
        [InlineKeyboardButton("🗑 Delete Email", callback_data="DEL")],
    ])

    caption = (
        "📬 <b>Temp Mail Bot</b>\n\n"
        "<b>⚡ Features:</b>\n"
        "• Generate disposable emails instantly\n"
        "• Shield from spam & phishing\n"
        "• Safe, fast & temporary inbox\n\n"
        "<b>📋 How to Use:</b>\n"
        "• Tap 📧 New Temp Mail\n"
        "• Copy email & use anywhere\n"
        "• Check inbox for messages\n"
    )

    msg_obj = update.message if hasattr(update, 'message') and update.message else update

    try:
        if WELCOME_VIDEO_URL:
            await msg_obj.reply_animation(
                animation=WELCOME_VIDEO_URL,
                caption=caption,
                parse_mode=ParseMode.HTML,
                reply_markup=keyboard,
            )
        else:
            await msg_obj.reply_text(
                caption,
                parse_mode=ParseMode.HTML,
                reply_markup=keyboard,
            )
    except Exception:
        await msg_obj.reply_text(
            caption,
            parse_mode=ParseMode.HTML,
            reply_markup=keyboard,
        )

# === /start ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # Channel check
    if REQUIRED_CHANNEL:
        try:
            member = await context.bot.get_chat_member(REQUIRED_CHANNEL, user_id)
            if member.status not in ("member", "creator", "administrator"):
                keyboard = InlineKeyboardMarkup([
                    [InlineKeyboardButton("📢 Join Channel", url=f"https://t.me/{REQUIRED_CHANNEL.replace('@','')}")],
                    [InlineKeyboardButton("✅ I Joined - Verify", callback_data="CHECK_JOIN")]
                ])
                return await update.message.reply_text(
                    f"🚫 Please join our channel first: {REQUIRED_CHANNEL}",
                    reply_markup=keyboard
                )
        except Exception:
            pass

    # Consent check
    if not USERS.get(str(user_id), False):
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ Accept & Continue", callback_data="ACCEPT")]
        ])
        return await update.message.reply_text(
            "📬 <b>Temp Mail Bot</b>\n\n"
            "Generate disposable mailboxes instantly.\n"
            "Protects you from spam, phishing, or leaks.\n\n"
            "<b>🛡️ Privacy Policy:</b>\n"
            "• No mail data saved. Mailboxes are temporary.\n"
            "• Any abuse is your responsibility.\n"
            "• Recommended for testing only.",
            parse_mode=ParseMode.HTML,
            reply_markup=keyboard,
        )

    await send_welcome(update, context)

# === Check Join ===
async def check_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    if REQUIRED_CHANNEL:
        try:
            member = await context.bot.get_chat_member(REQUIRED_CHANNEL, user_id)
            if member.status in ("member", "creator", "administrator"):
                await query.answer("✅ Verified! Send /start again.")
                await query.delete_message()
                return
        except Exception:
            pass
    await query.answer("❌ You haven't joined yet!", show_alert=True)

# === Accept Consent ===
async def accept_consent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    USERS[str(user_id)] = True
    save_users()
    await query.answer()
    try:
        await query.delete_message()
    except Exception:
        pass
    await send_welcome(query, context)

# === New Email ===
async def new_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id

    try:
        resp = requests.post(
            "https://api.internal.temp-mail.io/api/v3/email/new",
            json={"min_name_length": 10, "max_name_length": 10},
            timeout=10
        )
        data = resp.json()
        email = data["email"]
        token = data["token"]
    except Exception as e:
        logger.error("Error generating email: %s", e)
        await query.answer()
        return await query.message.reply_text("❌ Failed to generate email. Try again later.")

    user_sessions[user_id] = {
        "email": email,
        "token": token,
        "processed": set()
    }
    STATS["totalGenerated"] += 1
    save_stats()

    inbox_url = f"https://temp-mail.io/en/email/{email}/token/{token}"
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🌐 View Inbox", url=inbox_url)],
        [InlineKeyboardButton("📥 Check Inbox", callback_data="INBOX")],
        [InlineKeyboardButton("🗑 Delete Email", callback_data="DEL")],
    ])
    await query.answer()
    await query.message.reply_text(
        f"📧 <b>Your temporary email:</b> <code>{email}</code>",
        parse_mode=ParseMode.HTML,
        reply_markup=keyboard,
    )

# === Inbox ===
async def inbox(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    session = user_sessions.get(user_id)
    if not session:
        await query.answer()
        return await query.message.reply_text("❌ Generate an email first.")

    try:
        resp = requests.get(
            f"https://api.internal.temp-mail.io/api/v3/email/{session['email']}/messages",
            timeout=10
        )
        msgs = resp.json() if isinstance(resp.json(), list) else []
    except Exception as e:
        logger.error("Error fetching inbox: %s", e)
        await query.answer()
        return await query.message.reply_text("❌ Failed to fetch inbox.")

    if not msgs:
        await query.answer()
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔄 Refresh Inbox", callback_data="INBOX")]
        ])
        return await query.message.reply_text("📭 No messages yet.", reply_markup=keyboard)

    for m in msgs:
        if m["id"] in session["processed"]:
            continue
        session["processed"].add(m["id"])
        frm = sanitize(m.get("from", ""))
        subj = sanitize(m.get("subject", ""))
        body = sanitize(m.get("body_text", ""))
        view_url = f"https://temp-mail.io/en/message/{m['id']}"

        await query.message.reply_text(
            "📬 <b>New message!</b>\n"
            f"✈️ <b>From:</b> {frm}\n"
            f"🔰 <b>Subject:</b> {subj}\n"
            f"💬 <pre>{body[:3000]}</pre>",
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🌐 View", url=view_url)]]),
        )
    await query.answer()

# === Delete Email ===
async def delete_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    user_sessions.pop(user_id, None)
    STATS["totalDeleted"] += 1
    save_stats()
    await query.answer()
    await query.message.reply_text("🗑️ Email deleted.")

# === Stats ===
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    if user_id not in OWNER_IDS:
        await query.answer()
        return await query.message.reply_text("❌ Not authorized.")
    await query.answer()
    await query.message.reply_text(
        "📊 <b>Stats</b>\n"
        f"📧 Generated: <b>{STATS['totalGenerated']}</b>\n"
        f"🗑 Deleted: <b>{STATS['totalDeleted']}</b>\n"
        f"👥 Users: <b>{len(USERS)}</b>",
        parse_mode=ParseMode.HTML,
    )

# === Auto-polling for new emails ===
async def polling_loop(app):
    while True:
        for user_id, session in list(user_sessions.items()):
            try:
                resp = requests.get(
                    f"https://api.internal.temp-mail.io/api/v3/email/{session['email']}/messages",
                    timeout=10
                )
                msgs = resp.json() if isinstance(resp.json(), list) else []
            except Exception as e:
                logger.error("Polling error: %s", e)
                continue

            for m in msgs:
                if m["id"] in session["processed"]:
                    continue
                session["processed"].add(m["id"])
                text = sanitize(m.get("body_text", ""))
                try:
                    await app.bot.send_message(
                        chat_id=user_id,
                        text=f"📬 <b>New email received!</b>\n<pre>{text[:3000]}</pre>",
                        parse_mode=ParseMode.HTML
                    )
                except Exception:
                    pass
        await asyncio.sleep(5)

async def on_startup(app):
    app.create_task(polling_loop(app))

# === Main ===
def main():
    app = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .post_init(on_startup)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(check_join, pattern="^CHECK_JOIN$"))
    app.add_handler(CallbackQueryHandler(accept_consent, pattern="^ACCEPT$"))
    app.add_handler(CallbackQueryHandler(new_email, pattern="^NEW$"))
    app.add_handler(CallbackQueryHandler(inbox, pattern="^INBOX$"))
    app.add_handler(CallbackQueryHandler(delete_email, pattern="^DEL$"))
    app.add_handler(CallbackQueryHandler(stats, pattern="^STATS$"))

    app.run_polling()

if __name__ == "__main__":
    main()
