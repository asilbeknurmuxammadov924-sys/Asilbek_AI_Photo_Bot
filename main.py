import os
import asyncio
import base64
import logging
from io import BytesIO

from dotenv import load_dotenv
from openai import OpenAI
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes,
    ConversationHandler, filters
)

load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not BOT_TOKEN or not OPENAI_API_KEY:
    raise RuntimeError(" .env faylida TELEGRAM_BOT_TOKEN va OPENAI_API_KEY ni kiriting.")

client = OpenAI(api_key=OPENAI_API_KEY)
logging.basicConfig(level=logging.INFO)

MENU = ReplyKeyboardMarkup(
    [["🖼 Rasm yaratish"], ["✨ Rasm tahrirlash"]],
    resize_keyboard=True
)
WAIT_PROMPT, WAIT_PHOTO, WAIT_EDIT_PROMPT = range(3)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Assalomu alaykum! AI Photo Studio botiga xush kelibsiz.\n\n"
        "🖼 Rasm yaratish — matn orqali yangi rasm yarating.\n"
        "✨ Rasm tahrirlash — rasm yuboring va qanday o‘zgartirishni yozing.",
        reply_markup=MENU
    )
    return ConversationHandler.END

async def create_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Qanday rasm yaratish kerakligini batafsil yozing:")
    return WAIT_PROMPT

async def make_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = update.message.text.strip()
    if len(prompt) < 3:
        await update.message.reply_text("Iltimos, rasm tavsifini yozing.")
        return WAIT_PROMPT
    status = await update.message.reply_text("⏳ Rasm yaratilmoqda. Biroz kuting...")
    try:
        result = await asyncio.to_thread(
            client.images.generate,
            model="gpt-image-2",
            prompt=prompt,
            size="1024x1024"
        )
        image_bytes = base64.b64decode(result.data[0].b64_json)
        await update.message.reply_photo(
            photo=BytesIO(image_bytes),
            caption="✅ Rasm tayyor!"
        )
    except Exception as e:
        logging.exception("Image generation error")
        await update.message.reply_text(
            "Rasm yaratishda xatolik yuz berdi. API hisobingiz va limitlaringizni tekshiring."
        )
    finally:
        try:
            await status.delete()
        except Exception:
            pass
    return ConversationHandler.END

async def edit_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Tahrir qilinadigan rasmni yuboring.")
    return WAIT_PHOTO

async def receive_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Telegram photo yoki image document ko'rinishida yuborilgan rasmni qabul qiladi."""
    message = update.message

    if message.photo:
        # Oddiy Telegram rasmi
        media = message.photo[-1]
        filename = "input.jpg"
    elif message.document and message.document.mime_type and message.document.mime_type.startswith("image/"):
        # Fayl sifatida yuborilgan rasm (masalan, 14.JPG)
        media = message.document
        filename = message.document.file_name or "input.jpg"
    else:
        await message.reply_text("Iltimos, JPG, PNG yoki WEBP formatidagi rasm yuboring.")
        return WAIT_PHOTO

    extension = os.path.splitext(filename)[1].lower()
    if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
        mime_to_extension = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/webp": ".webp",
        }
        extension = mime_to_extension.get(getattr(media, "mime_type", None), ".jpg")
        filename = "input" + extension

    tg_file = await media.get_file()
    photo_bytes = BytesIO()
    await tg_file.download_to_memory(photo_bytes)
    context.user_data["photo_bytes"] = photo_bytes.getvalue()
    context.user_data["photo_filename"] = filename

    await message.reply_text(
        "Rasm qabul qilindi. ✅\n"
        "Endi rasmda nimani o‘zgartirish kerakligini yozing.\n"
        "Masalan: «Yuzni o‘zgartirmasdan yorug‘lik va ranglarni tabiiy yaxshila»."
    )
    return WAIT_EDIT_PROMPT

async def edit_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = update.message.text.strip()
    if len(prompt) < 3:
        await update.message.reply_text("Iltimos, tahrirlash topshirig‘ini yozing.")
        return WAIT_EDIT_PROMPT
    status = await update.message.reply_text("⏳ Rasm tahrir qilinmoqda...")
    try:
        image_file = BytesIO(context.user_data["photo_bytes"])
        image_file.name = context.user_data.get("photo_filename", "input.jpg")
        result = await asyncio.to_thread(
            client.images.edit,
            model="gpt-image-2",
            image=image_file,
            prompt=prompt,
            size="1024x1024"
        )
        image_bytes = base64.b64decode(result.data[0].b64_json)
        await update.message.reply_photo(
            photo=BytesIO(image_bytes),
            caption="✅ Tahrirlangan rasm tayyor!"
        )
    except Exception:
        logging.exception("Image editing error")
        await update.message.reply_text(
            "Rasmni tahrirlashda xatolik yuz berdi. API hisobingiz va limitlaringizni tekshiring."
        )
    finally:
        try:
            await status.delete()
        except Exception:
            pass
        context.user_data.pop("photo_bytes", None)
        context.user_data.pop("photo_filename", None)
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Bekor qilindi. Menyudan tanlang.", reply_markup=MENU)
    return ConversationHandler.END

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    conv = ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex("^🖼 Rasm yaratish$"), create_choice),
            MessageHandler(filters.Regex("^✨ Rasm tahrirlash$"), edit_choice),
        ],
        states={
            WAIT_PROMPT: [MessageHandler(filters.TEXT & ~filters.COMMAND, make_image)],
            WAIT_PHOTO: [MessageHandler(filters.PHOTO | filters.Document.IMAGE, receive_photo)],
            WAIT_EDIT_PROMPT: [MessageHandler(filters.TEXT & ~filters.COMMAND, edit_image)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True,
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.run_polling()

if __name__ == "__main__":
    main()
