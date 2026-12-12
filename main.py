
import os
import asyncio
from urllib.parse import quote_plus

from rubpy.bot import BotClient, filters

# =========================
# MUSICYAB CONFIG
# =========================

TOKEN = os.getenv("RUBIKA_BOT_TOKEN")

WEBHOOK_URL = os.getenv(
    "WEBHOOK_URL",
    "https://musicyab-zuxs.onrender.com"
).rstrip("/")

PORT = int(os.getenv("PORT", "10000"))

if not TOKEN:
    raise RuntimeError("RUBIKA_BOT_TOKEN is missing")

bot = BotClient(TOKEN)


# =========================
# START MESSAGE
# =========================

@bot.on_update(filters.private)
async def handle_message(client, update):

    message = update.new_message

    if not message:
        return

    text = (message.text or "").strip()

    print("New message received")

    # START
    if text.lower() in ["/start", "start"]:

        await update.reply(
            "سلام رفیق! 👋🎵\n\n"
            "به موزیک‌یاب خوش اومدی.\n\n"
            "🔎 اسم آهنگ رو بفرست.\n"
            "🎤 اسم خواننده رو بفرست.\n"
            "📝 بخشی از متن آهنگ رو بفرست.\n\n"
            "من لینک جست‌وجوی آهنگت رو برات آماده می‌کنم.\n\n"
            "❤️ MUSICYAB"
        )
        return

    # GREETING
    if text in ["سلام", "سلام مشتی", "hi", "hello"]:

        await update.reply(
            "سلام رفیق! ❤️🎵\n"
            "اسم آهنگ یا خواننده رو بفرست."
        )
        return

    # EMPTY MESSAGE
    if not text:

        await update.reply(
            "لطفاً اسم آهنگ یا خواننده رو به صورت متن بفرست."
        )
        return

    # SEARCH
    query = quote_plus(text)

    result = (
        "🎵 نتیجه جست‌وجوی موزیک‌یاب\n\n"
        f"🔴 YouTube Music:\n"
        f"https://music.youtube.com/search?q={query}\n\n"
        f"🟢 Spotify:\n"
        f"https://open.spotify.com/search/{query}\n\n"
        f"☁️ SoundCloud:\n"
        f"https://soundcloud.com/search?q={query}\n\n"
        f"🍎 Apple Music:\n"
        f"https://music.apple.com/search?term={query}\n\n"
        "❤️ امیدوارم آهنگ موردنظرت رو پیدا کنی!"
    )

    await update.reply(result)


# =========================
# START BOT
# =========================

async def main():

    print("Starting MUSICYAB...")
    print("Webhook mode enabled")

    await bot.run(
        webhook_url=WEBHOOK_URL,
        path="/rubika/webhook",
        host="0.0.0.0",
        port=PORT
    )


if __name__ == "__main__":
    asyncio.run(main())
    
