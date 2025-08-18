import os, logging, base64, requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

EMPIRE_API = os.environ.get("EMPIRE_API","http://127.0.0.1:8800")
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("EMPIRE online. Send text or voice note.")

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text or ""
    try:
        resp = requests.post(f"{EMPIRE_API}/chat", json={"message": user_text}, timeout=20).json()
        reply = resp.get("reply", "Okay.")
    except Exception as e:
        reply = f"EMPIRE error: {e}"
    await update.message.reply_text(reply)

async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file = await context.bot.get_file(update.message.voice.file_id)
    b = await file.download_as_bytearray()
    b64 = base64.b64encode(bytes(b)).decode("utf-8")
    try:
        r = requests.post(f"{EMPIRE_API}/hear", json={"audio_base64": b64, "language":"en"}, timeout=60).json()
        text = r.get("text", "(no transcribe)")
        resp2 = requests.post(f"{EMPIRE_API}/chat", json={"message": text}, timeout=20).json()
        reply = resp2.get("reply", text)
    except Exception as e:
        reply = f"EMPIRE error: {e}"
    await update.message.reply_text(reply)

def main():
    if not BOT_TOKEN:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN env var.")
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.VOICE, voice_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    app.run_polling()

if __name__ == '__main__':
    main()
