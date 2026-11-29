import logging
import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ContextTypes, ConversationHandler
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "9186300364:AAFhjLU2_wOU-KFaZ2ulvvHQVPbD-8TWvyo"
ADMIN_PASSWORD = "karbeenerrorfuntime"
DATA_FILE = "data.json"

VALID_KEYS = [
    "error-failed-5Q1C-JXVS", "error-failed-8QBF-4CAP", "error-failed-OEQ9-MDE1",
    "error-failed-2VKG-MLHH", "error-failed-CALG-LZBU", "error-failed-I0JK-QL4F",
    "error-failed-Q1IS-1PRI", "error-failed-65FA-976F", "error-failed-8ZW9-EUMB",
    "error-failed-74UT-0ALS", "error-failed-FWK3-AC0Y", "error-failed-YY7K-XR00",
    "error-failed-AY4U-PRLI", "error-failed-0000-COLJ", "error-failed-X6Q1-MIMT",
    "error-failed-3F9H-QP5S", "error-failed-B63J-PD7M", "error-failed-Q1Y4-DCL2",
    "error-failed-R6SC-TNLW", "error-failed-0O2Q-XNDP", "error-failed-HQBN-JTDM",
    "error-failed-UNR4-XJSB", "error-failed-3UYY-7MXT", "error-failed-457Z-7NKH",
    "error-failed-VQM3-DNKN", "error-failed-R1QG-MJEP", "error-failed-O5RB-MWEG",
    "error-failed-KOSK-003N", "error-failed-5G3O-TTAY", "error-failed-ICHG-7XMH",
    "error-failed-HA3Z-2QY9", "error-failed-XIFY-BZC3", "error-failed-SACR-VCTQ",
    "error-failed-YWZH-8ABW", "error-failed-R4XV-XVF3", "error-failed-Y78H-I9B8",
    "error-failed-Q7G0-MSE5", "error-failed-F94V-RQA0", "error-failed-3O90-O36A",
    "error-failed-R6MM-0TP5", "error-failed-1GKM-REQ7", "error-failed-IQOC-0T61",
    "error-failed-VL53-VWPC", "error-failed-R5ML-6PQG", "error-failed-CEUS-6I9Y",
    "error-failed-ZX80-O7SE", "error-failed-ZKAI-OXS1", "error-failed-B4SA-JUHV",
    "error-failed-2LPV-AEEF", "error-failed-QCJH-F9BJ", "error-failed-L2IZ-FZSQ",
    "error-failed-6ERK-0KE6", "error-failed-AUKR-1KI7", "error-failed-KSLR-UFEA",
    "error-failed-68F0-6YLK", "error-failed-XH19-CSFS", "error-failed-0TMU-M3RP",
    "error-failed-N55S-HHGP", "error-failed-OT21-N4Z4", "error-failed-OI5X-EQLA",
    "error-failed-T478-AS44", "error-failed-Z2WL-VP9D", "error-failed-L9SM-XCZV",
    "error-failed-49I8-ZCNA", "error-failed-R6BZ-VLYF", "error-failed-Q8BK-C4I7",
    "error-failed-7FPP-J4G4", "error-failed-KCLT-OYW1", "error-failed-TTHU-6MRB",
    "error-failed-YM5I-4JZH", "error-failed-UI8V-N9GH", "error-failed-SCGO-DDGT",
    "error-failed-4AWL-BRU2", "error-failed-7LIH-7ZT9", "error-failed-LGBL-KDXE",
    "error-failed-MBBS-UELA", "error-failed-PPDG-UTCX", "error-failed-CYWQ-1NED",
    "error-failed-6OUI-OV01", "error-failed-NHB4-SA0Z", "error-failed-J2VY-3V7N",
    "error-failed-PMP5-YPLY", "error-failed-BJEM-55M0", "error-failed-J4OT-PGFP",
    "error-failed-9CNG-FOTO", "error-failed-B3VK-II1E", "error-failed-S2VW-SFT4",
    "error-failed-OCPE-M74L", "error-failed-FWN6-OK0Y", "error-failed-I5NC-46WY",
    "error-failed-N48X-2L46", "error-failed-4KWK-9OB0", "error-failed-VK43-7KRO",
    "error-failed-2W53-XPO8", "error-failed-2FKQ-EXIF", "error-failed-DZBH-ZTJG",
    "error-failed-8AFS-AOAY", "error-failed-Q1NV-8DET", "error-failed-IO3D-72T8",
    "error-failed-7MHN-JCRP",
]

# States
WAIT_KEY = 1
WAIT_BROADCAST = 2
WAIT_UPDATE_TEXT = 3

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"used_keys": [], "users": [], "admin_id": None, "update_text": None, "update_file_id": None, "update_type": None}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def is_admin(user_id):
    data = load_data()
    return data.get("admin_id") == user_id

def is_user(user_id):
    data = load_data()
    return user_id in data.get("users", [])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if is_admin(user_id):
        await show_admin_menu(update, context)
        return ConversationHandler.END
    if is_user(user_id):
        await show_user_menu(update, context)
        return ConversationHandler.END
    await update.message.reply_text("🔑 Введите ваш ключ доступа:")
    return WAIT_KEY

async def handle_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip()
    data = load_data()

    if text == ADMIN_PASSWORD:
        data["admin_id"] = user_id
        save_data(data)
        await update.message.reply_text("✅ Вы вошли как администратор.")
        await show_admin_menu(update, context)
        return ConversationHandler.END

    if text in VALID_KEYS:
        if text in data.get("used_keys", []):
            await update.message.reply_text("❌ Этот ключ уже использован.")
            return WAIT_KEY
        data["used_keys"].append(text)
        if user_id not in data["users"]:
            data["users"].append(user_id)
        save_data(data)
        await update.message.reply_text("✅ Ключ принят! Добро пожаловать.")
        await show_user_menu(update, context)
        return ConversationHandler.END

    await update.message.reply_text("❌ Неверный ключ. Попробуйте ещё раз:")
    return WAIT_KEY

async def show_user_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("📥 Получить обновление", callback_data="get_update")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.message:
        await update.message.reply_text("Главное меню:", reply_markup=reply_markup)
    elif update.callback_query:
        await update.callback_query.message.edit_text("Главное меню:", reply_markup=reply_markup)

async def show_admin_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📤 Загрузить обновление", callback_data="upload_update")],
        [InlineKeyboardButton("📥 Получить обновление", callback_data="get_update")],
        [InlineKeyboardButton("📢 Разослать сообщение", callback_data="broadcast")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.message:
        await update.message.reply_text("Меню администратора:", reply_markup=reply_markup)
    elif update.callback_query:
        await update.callback_query.message.edit_text("Меню администратора:", reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data

    if data == "get_update":
        if not is_admin(user_id) and not is_user(user_id):
            await query.message.reply_text("❌ Нет доступа.")
            return
        db = load_data()
        if db.get("update_text") is None and db.get("update_file_id") is None:
            await query.message.reply_text("ℹ️ Обновлений пока нет.")
            return
        if db.get("update_file_id"):
            utype = db.get("update_type", "document")
            if utype == "photo":
                await query.message.reply_photo(db["update_file_id"], caption=db.get("update_text") or "")
            elif utype == "video":
                await query.message.reply_video(db["update_file_id"], caption=db.get("update_text") or "")
            elif utype == "audio":
                await query.message.reply_audio(db["update_file_id"], caption=db.get("update_text") or "")
            else:
                await query.message.reply_document(db["update_file_id"], caption=db.get("update_text") or "")
        else:
            await query.message.reply_text(db["update_text"])

    elif data == "upload_update":
        if not is_admin(user_id):
            await query.message.reply_text("❌ Нет доступа.")
            return
        context.user_data["waiting_update"] = True
        await query.message.reply_text("📎 Отправьте текст или файл для обновления:")

    elif data == "broadcast":
        if not is_admin(user_id):
            await query.message.reply_text("❌ Нет доступа.")
            return
        context.user_data["waiting_broadcast"] = True
        await query.message.reply_text("✉️ Введите текст для рассылки:")

    elif data == "menu":
        if is_admin(user_id):
            await show_admin_menu(update, context)
        elif is_user(user_id):
            await show_user_menu(update, context)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    msg = update.message

    # Upload update
    if context.user_data.get("waiting_update") and is_admin(user_id):
        db = load_data()
        if msg.document:
            db["update_file_id"] = msg.document.file_id
            db["update_type"] = "document"
            db["update_text"] = msg.caption or ""
        elif msg.photo:
            db["update_file_id"] = msg.photo[-1].file_id
            db["update_type"] = "photo"
            db["update_text"] = msg.caption or ""
        elif msg.video:
            db["update_file_id"] = msg.video.file_id
            db["update_type"] = "video"
            db["update_text"] = msg.caption or ""
        elif msg.audio:
            db["update_file_id"] = msg.audio.file_id
            db["update_type"] = "audio"
            db["update_text"] = msg.caption or ""
        elif msg.text:
            db["update_text"] = msg.text
            db["update_file_id"] = None
            db["update_type"] = None
        else:
            await msg.reply_text("❌ Неподдерживаемый тип файла.")
            return
        save_data(db)
        context.user_data["waiting_update"] = False
        await msg.reply_text("✅ Обновление сохранено!")
        keyboard = [[InlineKeyboardButton("◀️ Меню", callback_data="menu")]]
        await msg.reply_text("", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    # Broadcast
    if context.user_data.get("waiting_broadcast") and is_admin(user_id):
        db = load_data()
        users = db.get("users", [])
        text = msg.text
        if not text:
            await msg.reply_text("❌ Отправьте текстовое сообщение.")
            return
        sent = 0
        failed = 0
        for uid in users:
            try:
                await context.bot.send_message(uid, f"📢 Сообщение от администратора:\n\n{text}")
                sent += 1
            except Exception:
                failed += 1
        context.user_data["waiting_broadcast"] = False
        await msg.reply_text(f"✅ Отправлено: {sent}, не доставлено: {failed}")
        keyboard = [[InlineKeyboardButton("◀️ Меню", callback_data="menu")]]
        await msg.reply_text("", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    # Not logged in
    if not is_admin(user_id) and not is_user(user_id):
        await msg.reply_text("🔑 Введите /start чтобы войти.")

def main():
    app = Application.builder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            WAIT_KEY: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_key)],
        },
        fallbacks=[CommandHandler("start", start)],
    )

    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))

    logger.info("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()
