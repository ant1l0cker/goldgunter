import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# Logging configuration
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# Configuration
BOT_TOKEN = "8738035026:AAGdhQl9dd5lZJvn8gdNNlmhBKTnQe0r_oE"
ADMIN_CHAT_ID = 6869256749

# Product Catalog
PRODUCTS = {
    "prod_gh": {
        "name": "MT5 GOLD HUNTER EA / BOT",
        "desc": "Automated Expert Advisor optimized for XAUUSD / Gold trading.",
        "price": "$15",
    },
    "prod_vp": {
        "name": "MT5 Session Volume Profiles",
        "desc": "Precision volume profile indicator for MetaTrader 5.",
        "price": "$10",
    },
    "prod_sa": {
        "name": "TradingView STAGE ANALYSIS V1.4",
        "desc": "Custom indicator for identifying market cycle stages on TradingView.",
        "price": "$10",
    },
}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    keyboard = [
        [
            InlineKeyboardButton(
                "🤖 MT5 GOLD HUNTER BOT", callback_data="prod_gh"
            )
        ],
        [
            InlineKeyboardButton(
                "📊 MT5 Session Volume Profiles", callback_data="prod_vp"
            )
        ],
        [
            InlineKeyboardButton(
                "📈 TradingView STAGE ANALYSIS V1.4", callback_data="prod_sa"
            )
        ],
        [
            InlineKeyboardButton(
                "💬 Support & Inquiries", callback_data="support"
            )
        ],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    msg = f"Welcome {user.first_name}! 👋\n\n🏆 GOLDHUNTER TRADING TOOLS STORE\nSelect an EA or indicator below to view details and order:"
    await update.message.reply_text(msg, reply_markup=reply_markup)


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data in PRODUCTS:
        item = PRODUCTS[query.data]
        context.user_data["selected_product"] = item["name"]
        context.user_data["selected_price"] = item["price"]

        checkout_keyboard = [
            [
                InlineKeyboardButton(
                    f"💳 Generate Invoice ({item['price']})",
                    callback_data=f"invoice_{query.data}",
                )
            ],
            [InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")],
        ]
        reply_markup = InlineKeyboardMarkup(checkout_keyboard)
        text = f"📦 Item: {item['name']}\n💵 Price: {item['price']}\n\n📝 Description:\n{item['desc']}\n\nClick below to generate your payment invoice."
        await query.edit_message_text(text=text, reply_markup=reply_markup)

    elif query.data.startswith("invoice_"):
        product_key = query.data.replace("invoice_", "")
        item = PRODUCTS.get(
            product_key, {"name": "Trading Tool", "price": "N/A"}
        )
        btc_address = "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh"

        paid_keyboard = [
            [
                InlineKeyboardButton(
                    "✅ I Have Made Payment", callback_data="submit_proof"
                )
            ],
            [InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")],
        ]
        reply_markup = InlineKeyboardMarkup(paid_keyboard)
        text = f"🧾 INVOICE FOR {item['name']}\n\n💰 Amount: {item['price']}\n🪙 Bitcoin Address:\n{btc_address}\n\nAfter sending payment, click 'I Have Made Payment' below to submit your transaction hash or confirmation."
        await query.edit_message_text(text=text, reply_markup=reply_markup)

    elif query.data == "submit_proof":
        context.user_data["awaiting_proof"] = True
        await query.edit_message_text(
            "📥 Please reply to this message with your Transaction Hash (TxID) or payment link to confirm your order."
        )

    elif query.data == "support":
        back_keyboard = [
            [InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(back_keyboard)
        await query.edit_message_text(
            "📩 For support or setup assistance, message admin directly.",
            reply_markup=reply_markup,
        )

    elif query.data == "main_menu":
        context.user_data["awaiting_proof"] = False
        keyboard = [
            [
                InlineKeyboardButton(
                    "🤖 MT5 GOLD HUNTER BOT", callback_data="prod_gh"
                )
            ],
            [
                InlineKeyboardButton(
                    "📊 MT5 Session Volume Profiles", callback_data="prod_vp"
                )
            ],
            [
                InlineKeyboardButton(
                    "📈 TradingView STAGE ANALYSIS V1.4",
                    callback_data="prod_sa",
                )
            ],
            [
                InlineKeyboardButton(
                    "💬 Support & Inquiries", callback_data="support"
                )
            ],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "Select a trading tool below to proceed:", reply_markup=reply_markup
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("awaiting_proof"):
        user = update.effective_user
        proof_text = update.message.text
        product = context.user_data.get("selected_product", "Trading Tool")
        price = context.user_data.get("selected_price", "N/A")
        username = f"@{user.username}" if user.username else "No Username"

        admin_alert = f"🚨 NEW TRADING TOOL ORDER 🚨\n\n👤 Buyer: {user.full_name}\n🆔 User ID: {user.id}\n🏷️ Username: {username}\n🤖 Product: {product}\n💰 Price: {price}\n🔗 TxID / Proof:\n{proof_text}"

        try:
            await context.bot.send_message(
                chat_id=ADMIN_CHAT_ID, text=admin_alert
            )
            await update.message.reply_text(
                "✅ Payment Proof Received!\n\nYour order is being verified. Once confirmed, your files/license key will be delivered directly in this chat."
            )
        except Exception as e:
            logging.error(f"Failed to send admin notification: {e}")
            await update.message.reply_text(
                "⚠️ Verification error. Please contact support."
            )

        context.user_data["awaiting_proof"] = False


if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )
    print("GoldHunter Bot is active...")
    app.run_polling()
