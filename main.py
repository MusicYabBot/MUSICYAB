
import os
from aiohttp import web
from rubpy.bot import BotClient

TOKEN = os.getenv("RUBIKA_BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("RUBIKA_BOT_TOKEN is missing")

bot = BotClient(TOKEN)


@bot.on_update()
async def handle_message(client, update):
    message = update.new_message
    if not message:
        return

    text = (message.text or "").strip()

    if text == "/start":
        await update.reply(
            "سلام! 🎵 به موزیک‌یاب خوش اومدی!\n"
            "اسم آهنگ، خواننده یا بخشی از متن ترانه رو بفرست."
        )
        return

    if not text:
        await update.reply("لطفاً اسم آهنگ یا خواننده رو بنویس.")
        return

    from urllib.parse import quote_plus
    q = quote_plus(text)

    result = (
        "🎵 نتایج جست‌وجوی موزیک:\n\n"
        f"▶️ YouTube Music:\nhttps://music.youtube.com/search?q={q}\n\n"
        f"🎧 Spotify:\nhttps://open.spotify.com/search/{q}\n\n"
        f"☁️ SoundCloud:\nhttps://soundcloud.com/search?q={q}\n\n"
        f"🍎 Apple Music:\nhttps://music.apple.com/search?term={q}"
    )

    await update.reply(result)


async def health(request):
    return web.Response(text="MUSICYAB is running!")


async def main():
    app = web.Application()
    app.router.add_get("/", health)

    runner = web.AppRunner(app)
    await runner.setup()

    port = int(os.environ.get("PORT", "10000"))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

    print("MUSICYAB started")
    await bot.run()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
  
