
import os
import re
from collections import Counter
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 BOT NUMBER COUNTER\n\n"
        "Kirim file TXT berisi daftar nomor.\n"
        "Bot akan menghitung total, unik, duplikat, "
        "dan format nomor."
    )

async def count_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document

    if not doc.file_name.lower().endswith(".txt"):
        await update.message.reply_text("Kirim file TXT saja.")
        return

    file = await context.bot.get_file(doc.file_id)
    data = await file.download_as_bytearray()

    try:
        content = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        await update.message.reply_text("File harus berformat UTF-8.")
        return

    numbers = [x.strip() for x in content.splitlines() if x.strip()]

    def valid(number):
        cleaned = re.sub(r"[\s()+.-]", "", number)
        return bool(re.fullmatch(r"\d{7,15}", cleaned))

    cleaned_numbers = [
        re.sub(r"[\s()+.-]", "", n)
        for n in numbers
    ]

    total = len(numbers)
    unique = len(set(cleaned_numbers))
    duplicate = total - unique
    valid_count = sum(valid(n) for n in numbers)
    invalid_count = total - valid_count

    result = (
        "📊 STATISTIK RINGKASAN\n"
        "------------------------\n"
        f"Total Nomor       : {total}\n"
        f"Nomor Unik        : {unique}\n"
        f"Nomor Duplikat    : {duplicate}\n"
        f"Format Valid      : {valid_count}\n"
        f"Format Tidak Valid: {invalid_count}\n"
        "------------------------\n"
        "✅ PROSES SELESAI"
    )

    await update.message.reply_text(result)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.Document.ALL, count_file))

app.run_polling()

