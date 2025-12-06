import logging
import json
import os
import threading
from flask import Flask

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton
)
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters
)

# --- KEEP-ALIVE SERVER FOR RENDER ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is Running on Render!"

def run_web():
    app.run(host="0.0.0.0", port=10000)

# --- CONFIGURATION ---
TOKEN = 'Token' 
ADMIN_ID = 1953106131
DB_FILE = "users.json" 
POINTS_PER_ORDER = 10  # Order တစ်ခုအောင်မြင်တိုင်း ပေးမည့် အမှတ်

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- DATABASE FUNCTIONS ---
def load_data():
    if not os.path.exists(DB_FILE):
        return {}
    try:
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# Global Data Variable
USER_DB = load_data()

def get_user(user_id):
    """User Data ကိုဆွဲထုတ်ခြင်း (Data မစုံရင် Auto ပြင်ပေးသည်)"""
    str_id = str(user_id)
    if str_id not in USER_DB:
        USER_DB[str_id] = {"points": 0, "orders": 0}
        save_data(USER_DB)

    if "orders" not in USER_DB[str_id]:
        USER_DB[str_id]["orders"] = 0
        save_data(USER_DB)

    if "points" not in USER_DB[str_id]:
        USER_DB[str_id]["points"] = 0
        save_data(USER_DB)

    return USER_DB[str_id]

def add_points(user_id):
    str_id = str(user_id)
    get_user(user_id)
    USER_DB[str_id]["points"] += POINTS_PER_ORDER
    USER_DB[str_id]["orders"] += 1
    save_data(USER_DB)
    return USER_DB[str_id]["points"]

# --- PRICE DATA ---
PRICES = {
    "steam_us": {
        "text": "Steam Wallet (🇺🇸 US)",
        "items": {"$5": "18,000 Ks", "$10": "36,000 Ks", "$20": "72,000 Ks", "$50": "180,000 Ks"}
    },
    "steam_sg": {
        "text": "Steam Wallet (🇸🇬 SG)",
        "items": {"$10 SGD": "25,000 Ks", "$20 SGD": "50,000 Ks", "$50 SGD": "125,000 Ks"}
    },
    "steam_in": {
        "text": "Steam Wallet (🇮🇳 India)",
        "items": {"₹500": "20,000 Ks", "₹1000": "40,000 Ks"}
    },
    "steam_th": {
        "text": "Steam Wallet (🇹🇭 Thai)",
        "items": {"฿350": "30,000 Ks", "฿1000": "85,000 Ks"}
    },
    "steam_ar": {
        "text": "Steam Wallet (🇦🇷 Argentina)",
        "items": {"1000 ARS": "5,000 Ks", "2000 ARS": "10,000 Ks"}
    },
    "steam_tr": {
        "text": "Steam Wallet (🇹🇷 Turkey)",
        "items": {"100 TL": "12,000 Ks", "200 TL": "24,000 Ks"}
    },

    "apple_us": {
        "text": "Apple Gift Card (🇺🇸 US)",
        "items": {"$5": "19,000 Ks", "$10": "38,000 Ks", "$15": "57,000 Ks"}
    },
    "apple_sg": {
        "text": "Apple Gift Card (🇸🇬 SG)",
        "items": {"$10 SGD": "26,000 Ks", "$20 SGD": "52,000 Ks"}
    },
    "apple_tr": {
        "text": "Apple Gift Card (🇹🇷 Turkey)",
        "items": {"25 TL": "4,000 Ks", "50 TL": "8,000 Ks"}
    },

    "psn_us": {
        "text": "PSN Gift Card (🇺🇸 US)",
        "items": {"$10": "37,000 Ks", "$25": "90,000 Ks", "$50": "180,000 Ks"}
    },
    "psn_sg": {
        "text": "PSN Gift Card (🇸🇬 SG)",
        "items": {"$20 SGD": "55,000 Ks", "$50 SGD": "135,000 Ks"}
    },

    "nintendo_us": {
        "text": "Nintendo eShop (🇺🇸 US)",
        "items": {"$10": "36,000 Ks", "$20": "72,000 Ks", "$50": "180,000 Ks"}
    },
    "nintendo_jp": {
        "text": "Nintendo eShop (🇯🇵 Japan)",
        "items": {"¥1000": "25,000 Ks", "¥3000": "75,000 Ks"}
    },
    "nintendo_sg": {
        "text": "Nintendo eShop (🇸🇬 SG)",
        "items": {"$20 SGD": "55,000 Ks", "$50 SGD": "130,000 Ks"}
    },
    "nintendo_uk": {
        "text": "Nintendo eShop (🇬🇧 UK)",
        "items": {"£15": "60,000 Ks", "£25": "100,000 Ks"}
    }
}

# --- MAIN KEYBOARD ---
async def show_persistent_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [KeyboardButton("🛍️ ဈေးဝယ်ရန်"), KeyboardButton("🎁 ပရိုမိုးရှင်း")],
        [KeyboardButton("👤 မိမိအကောင့်"), KeyboardButton("📞 ဆက်သွယ်ရန်")]
    ]
    markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)

    await update.message.reply_text(
        "🏠 **Kyaw Gyi Game Shop Main Menu**\n\nအောက်ပါ Menu မှတဆင့် ဝန်ဆောင်မှုများကို ရယူနိုင်ပါသည်။",
        reply_markup=markup,
        parse_mode='Markdown'
    )

# --- SHOP CATEGORY MENU ---
async def show_shop_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Steam Wallet", callback_data='steam_main')],
        [InlineKeyboardButton("Apple Gift Card", callback_data='apple_main')],
        [InlineKeyboardButton("PSN Gift Card", callback_data='psn_main')],
        [InlineKeyboardButton("Nintendo eShop", callback_data='nintendo_main')],
    ]
    markup = InlineKeyboardMarkup(keyboard)

    if update.message:
        await update.message.reply_text("မိမိဝယ်ယူလိုသော ကဒ်အမျိုးအစားကို ရွေးချယ်ပါ -",
                                        reply_markup=markup)
    else:
        await update.callback_query.edit_message_text("မိမိဝယ်ယူလိုသော ကဒ်အမျိုးအစားကို ရွေးချယ်ပါ -",
                                                      reply_markup=markup)

# --- START ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    get_user(update.effective_user.id)
    await show_persistent_menu(update, context)

# --- TEXT INPUT HANDLER ---
async def handle_text_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user = update.message.from_user
    user_data = get_user(user.id)

    if text == "🛍️ ဈေးဝယ်ရန်":
        await show_shop_categories(update, context)

    elif text == "🎁 ပရိုမိုးရှင်း":
        await update.message.reply_text("လောလောဆယ် Promotion မရှိသေးပါ။")

    elif text == "👤 မိမိအကောင့်":
        points = user_data.get("points", 0)
        orders = user_data.get("orders", 0)

        msg = (
            f"👤 **User Information**\n\n"
            f"Name: {user.first_name}\n"
            f"ID: `{user.id}`\n"
            f"🛒 Total Orders: {orders}\n"
            f"💎 Total Points: {points}\n"
        )
        await update.message.reply_text(msg, parse_mode="Markdown")

    elif text == "📞 ဆက်သွယ်ရန်":
        await update.message.reply_text("အကူအညီလိုပါက @KyawGyi သို့ ဆက်သွယ်နိုင်ပါသည်။")

# --- CALLBACK HANDLER ---
async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # ADMIN CALLBACKS
    if data.startswith("admin|"):
        if query.from_user.id != ADMIN_ID:
            return

        parts = data.split('|')
        action = parts[1]
        user_id = int(parts[2])

        if action == "accept":
            await query.edit_message_caption(
                caption=f"✅ **Accepted**\nUser ID: `{user_id}`\n\nCommand:\n`/send {user_id} CODE_HERE`",
                parse_mode='Markdown'
            )
            await context.bot.send_message(
                chat_id=user_id,
                text="✅ **Payment Accepted!**\nAdmin မကြာမီ Code ပို့ပေးမည်။",
                parse_mode='Markdown'
            )

        elif action == "reject":
            await query.edit_message_caption(
                caption=f"❌ Rejected\nUser ID: `{user_id}`",
                parse_mode='Markdown'
            )
            await context.bot.send_message(
                chat_id=user_id,
                text="❌ Payment Rejected! Screenshot မှားနေပါသည်။",
                parse_mode='Markdown'
            )

        return

    # CATEGORY MENUS
    if data == 'steam_main':
        keyboard = [
            [InlineKeyboardButton("🇺🇸 US", callback_data='steam_us'),
             InlineKeyboardButton("🇸🇬 SG", callback_data='steam_sg')],
            [InlineKeyboardButton("🇮🇳 India", callback_data='steam_in'),
             InlineKeyboardButton("🇹🇭 Thai", callback_data='steam_th')],
            [InlineKeyboardButton("🇦🇷 Argentina", callback_data='steam_ar'),
             InlineKeyboardButton("🇹🇷 Turkey", callback_data='steam_tr')],
            [InlineKeyboardButton("🔙 Back", callback_data='shop_main')]
        ]
        await query.edit_message_text("Steam Region ရွေးပါ:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data == 'apple_main':
        keyboard = [
            [InlineKeyboardButton("🇺🇸 US", callback_data='apple_us')],
            [InlineKeyboardButton("🇸🇬 SG", callback_data='apple_sg')],
            [InlineKeyboardButton("🇹🇷 TR", callback_data='apple_tr')],
            [InlineKeyboardButton("🔙 Back", callback_data='shop_main')]
        ]
        await query.edit_message_text("Apple Region ရွေးပါ:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data == 'psn_main':
        keyboard = [
            [InlineKeyboardButton("🇺🇸 US", callback_data='psn_us')],
            [InlineKeyboardButton("🇸🇬 SG", callback_data='psn_sg')],
            [InlineKeyboardButton("🔙 Back", callback_data='shop_main')]
        ]
        await query.edit_message_text("PSN Region ရွေးပါ:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data == 'nintendo_main':
        keyboard = [
            [InlineKeyboardButton("🇺🇸 US", callback_data='nintendo_us')],
            [InlineKeyboardButton("🇯🇵 JP", callback_data='nintendo_jp')],
            [InlineKeyboardButton("🇸🇬 SG", callback_data='nintendo_sg')],
            [InlineKeyboardButton("🇬🇧 UK", callback_data='nintendo_uk')],
            [InlineKeyboardButton("🔙 Back", callback_data='shop_main')]
        ]
        await query.edit_message_text("Nintendo Region ရွေးပါ:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    # SHOW PRICE LIST
    if data in PRICES:
        cat = PRICES[data]
        keyboard = [
            [InlineKeyboardButton(f"{amount} - {price}", callback_data=f"buy|{data}|{amount}|{price}")]
            for amount, price in cat["items"].items()
        ]
        keyboard.append([InlineKeyboardButton("🔙 Back", callback_data=data.split('_')[0] + "_main")])

        await query.edit_message_text(
            f"{cat['text']} Amount ရွေးပါ:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    # BUY PROCESS
    if data.startswith("buy|"):
        _, cat, amount, price = data.split("|")
        context.user_data["order"] = f"{PRICES[cat]['text']} ({amount})"
        context.user_data["price"] = price

        await query.edit_message_text(
            f"🛒 သင်ရွေးထားသည်: {amount}\n"
            f"💰 Giá: {price}\n\n"
            "KPay: `09xxxxxxxx`\n"
            "Wave: `09xxxxxxxx`\n\n"
            "ငွေလွှဲပြီး Screenshot ကို ဒီနေရာမှာပို့ပါ။",
            parse_mode="Markdown"
        )

# --- PHOTO HANDLER ---
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    order_info = context.user_data.get("order", "Unknown")

    caption = (
        f"🔔 **New Order**\n"
        f"👤 {user.first_name} (ID: `{user.id}`)\n"
        f"🛒 {order_info}"
    )

    keyboard = [
        [
            InlineKeyboardButton("✅ Accept", callback_data=f"admin|accept|{user.id}"),
            InlineKeyboardButton("❌ Reject", callback_data=f"admin|reject|{user.id}")
        ]
    ]

    await context.bot.send_photo(
        chat_id=ADMIN_ID,
        photo=update.message.photo[-1].file_id,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )

    await update.message.reply_text("📸 Screenshot လက်ခံပြီး Admin ဆီ ပို့ပေးထားပါတယ်။")

# --- SEND CODE TO USER ---
async def send_code_to_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return

    args = context.args
    if len(args) < 2:
        await update.message.reply_text("Usage: /send <user_id> <code>")
        return

    user_id = int(args[0])
    code = " ".join(args[1:])

    new_points = add_points(user_id)

    await context.bot.send_message(
        chat_id=user_id,
        text=(
            "🎉 **Order Completed!**\n\n"
            "Your Code:\n"
            f"`{code}`\n\n"
            f"💎 Earned: {POINTS_PER_ORDER} Points\n"
            f"🏆 Total Points: {new_points}"
        ),
        parse_mode="Markdown"
    )

    await update.message.reply_text(f"✔ Code sent to User {user_id}")

# --- MAIN RUN ---
if __name__ == '__main__':
    threading.Thread(target=run_web, daemon=True).start()

    application = ApplicationBuilder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_input))
    application.add_handler(CallbackQueryHandler(menu_callback))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(CommandHandler("send", send_code_to_user))

    print("Bot is running on Render...")
    application.run_polling()