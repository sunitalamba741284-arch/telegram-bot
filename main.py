import os
import asyncio
import time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

BOT_TOKEN = os.environ["BOT_TOKEN"]
OWNER_ID = 8132091456

PROXIES = [
    {
        "label": "Proxy 1",
        "server": "quick.proxytg.space",
        "port": 8443,
        "url": "tg://proxy?server=quick.proxytg.space&port=8443&secret=7pYsM5sVoOVZJ6IgAkf9kAdxdWljay5wcm94eXRnLnNwYWNl",
    },
    {
        "label": "Proxy 2",
        "server": "login.klyuch1k.org",
        "port": 443,
        "url": "tg://proxy?server=login.klyuch1k.org&port=443&secret=7nsNUiP7BISTOCOo4OgjGUxsb2dpbi5rbHl1Y2gxay5vcmc",
    },
    {
        "label": "Proxy 3",
        "server": "iran.protocolsix.info",
        "port": 25565,
        "url": "tg://proxy?server=iran.protocolsix.info&port=25565&secret=7hYDAQIAAQAB_AMDhuJMOt1iaXNjb3R0aS55ZWt0YW5ldC5jb20",
    },
]

FREE_VPNS = [
    {
        "label": "☁️ Cloudflare WARP (1.1.1.1)",
        "info": "Sabse best free VPN — fast aur safe",
        "android": "https://play.google.com/store/apps/details?id=com.cloudflare.onedotone",
        "ios": "https://apps.apple.com/app/id1423538627",
    },
    {
        "label": "🔐 Psiphon VPN",
        "info": "Censor bypass ke liye best — bilkul free",
        "android": "https://play.google.com/store/apps/details?id=com.psiphon3",
        "ios": "https://apps.apple.com/app/id1276263909",
    },
    {
        "label": "🛡 ProtonVPN Free",
        "info": "No logs, unlimited data — free plan available",
        "android": "https://play.google.com/store/apps/details?id=ch.protonvpn.android",
        "ios": "https://apps.apple.com/app/id1437005087",
    },
]


async def check_latency(server: str, port: int, timeout: float = 3.0) -> float:
    try:
        start = time.monotonic()
        _, writer = await asyncio.wait_for(
            asyncio.open_connection(server, port), timeout=timeout
        )
        latency = time.monotonic() - start
        writer.close()
        await writer.wait_closed()
        return latency
    except Exception:
        return float("inf")


async def get_sorted_proxies():
    latencies = await asyncio.gather(
        *[check_latency(p["server"], p["port"]) for p in PROXIES]
    )
    return sorted(zip(latencies, PROXIES), key=lambda x: x[0])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user

    await update.message.reply_text("⏳ Best proxy dhundh raha hoon...")

    ranked = await get_sorted_proxies()

    keyboard = []
    for i, (latency, proxy) in enumerate(ranked):
        if latency == float("inf"):
            label = f"❌ {proxy['label']} (offline)"
        elif i == 0:
            label = f"⚡ {proxy['label']} (fastest - {int(latency * 1000)}ms)"
        else:
            label = f"🔌 {proxy['label']} ({int(latency * 1000)}ms)"
        keyboard.append([InlineKeyboardButton(label, url=proxy["url"])])

    keyboard.append([InlineKeyboardButton("🛡 Free VPN Options", callback_data="vpn_menu")])

    await update.message.reply_text(
        "🚀 Free MTProto Proxy Available\n\n"
        "⚡ = sabse fast proxy — pehle isko try karo!\n"
        "Agar ek kaam na kare toh doosra try karo.\n\n"
        "🛡 VPN bhi chahiye? Neeche button dabao!",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

    name = user.full_name or "Unknown"
    username = f"@{user.username}" if user.username else "no username"
    await context.bot.send_message(
        chat_id=OWNER_ID,
        text=f"👤 New User!\nName: {name}\nUsername: {username}\nUser ID: {user.id}",
    )


async def vpn_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard, text = [], "🛡 *Free VPN Options*\n\nNeeche se apna VPN choose karo:\n\n"
    for vpn in FREE_VPNS:
        text += f"{vpn['label']}\n_{vpn['info']}_\n\n"
        keyboard.append([
            InlineKeyboardButton("🤖 Android", url=vpn["android"]),
            InlineKeyboardButton("🍎 iPhone", url=vpn["ios"]),
        ])
    await update.message.reply_text(
        text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown"
    )


async def vpn_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    keyboard, text = [], "🛡 *Free VPN Options*\n\nNeeche se apna VPN choose karo:\n\n"
    for vpn in FREE_VPNS:
        text += f"{vpn['label']}\n_{vpn['info']}_\n\n"
        keyboard.append([
            InlineKeyboardButton("🤖 Android", url=vpn["android"]),
            InlineKeyboardButton("🍎 iPhone", url=vpn["ios"]),
        ])
    await query.message.reply_text(
        text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown"
    )


def main() -> None:
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("vpn", vpn_command))
    app.add_handler(CallbackQueryHandler(vpn_button, pattern="^vpn_menu$"))
    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
