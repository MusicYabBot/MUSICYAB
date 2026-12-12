import os
import asyncio
from urllib.parse import quote_plus

from rubpy.bot import BotClient, filters


TOKEN = os.getenv("RUBIKA_BOT_TOKEN")
WEBHOOK_URL = os.getenv(
    "WEBHOOK_URL",
    "https://musicyab-zuxs.onrender.com"
).rstrip("/")

PORT = int(os.getenv("PORT", "10000"))

if not TOKEN:
    raise RuntimeError("RUBIKA_BOT_TOKEN is missing")

bot = BotClient(TOKEN)


@bot.on_update(filters.private)
async def handle_message(client, message):
    try:
        text = (message.text or "").strip()

        if not text:
            await message.reply(
                "🎵 لطفاً اسم آهنگ یا خواننده را به صورت متن بفرست."
            )
            return

        if text.lower() in ["/start", "start"]:
            await message.reply(
                "سلام رفیق! 👋🎵\n\n"
                "به موزیک‌یاب خوش اومدی.\n\n"
                "🔎 اسم آهنگ رو بفرست.\n"
                "🎤 اسم خواننده رو بفرست.\n"
                "📝 بخشی از متن آهنگ رو بفرست.\n\n"
                "من لینک جست‌وجوی آهنگت رو آماده می‌کنم.\n\n"
                "❤️ MUSICYAB"
            )
            return

        if text.lower() in ["سلام", "سلام مشتی", "hi", "hello"]:
            await message.reply(
                "سلام رفیق! ❤️🎵\n"
                "اسم آهنگ یا خواننده رو بفرست."
            )
            return

        query = quote_plus(text)

        result = (
            "🎵 نتیجه جست‌وجوی موزیک‌یاب\n\n"
            "🔴 YouTube Music:\n"
            f"https://music.youtube.com/search?q={query}\n\n"
            "🟢 Spotify:\n"
            f"https://open.spotify.com/search/{query}\n\n"
            "☁️ SoundCloud:\n"
            f"https://soundcloud.com/search?q={query}\n\n"
            "🍎 Apple Music:\n"
            f"https://music.apple.com/search?term={query}\n\n"
            "❤️ امیدوارم آهنگ موردنظرت رو پیدا کنی!"
        )

        await message.reply(result)

    except Exception as error:
        print("MESSAGE ERROR:", repr(error))


async def main():
    print("STARTING MUSICYAB...")
    print("WEBHOOK URL:", WEBHOOK_URL)
    print("PORT:", PORT)

    await bot.run(
        webhook_url=WEBHOOK_URL,
        path="/rubika/webhook",
        host="0.0.0.0",
        port=PORT
    )


if __name__ == "__main__":
    asyncio.run(main())
