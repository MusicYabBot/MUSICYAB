
import os
import asyncio
from urllib.parse import quote_plus

from aiohttp import web
from rubpy.bot import BotClient, filters

TOKEN = os.getenv("RUBIKA_BOT_TOKEN")
WEBHOOK_URL = os.getenv(
    "WEBHOOK_URL",
    "https://musicyab-zuxs.onrender.com"
).rstrip("/")
PORT = int(os.getenv("PORT", "10000"))
WEBHOOK_PATH = "/rubika/webhook"

if not TOKEN:
    raise RuntimeError("RUBIKA_BOT_TOKEN is missing")

bot = BotClient(TOKEN)


@bot.on_update(filters.private)
async def handle_message(client, update):
    message = update.new_message
    if not message:
        return

    text = (message.text or "").strip()
    print("New message received")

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

    if text.lower() in ["سلام", "سلام مشتی", "hi", "hello"]:
        await update.reply(
            "سلام رفیق! ❤️🎵\n"
            "اسم آهنگ یا خواننده رو بفرست."
        )
        return

    if not text:
        await update.reply("لطفاً اسم آهنگ یا خواننده رو بفرست.")
        return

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


async def health(request):
    return web.Response(text="MUSICYAB is running!")


async def main():
    print("Starting MUSICYAB...")

    # آماده‌سازی ربات
    await bot.start()

    # ابتدا وب‌سرور Render را باز می‌کنیم
    app = web.Application()
    app.router.add_get("/", health)

    webhook_base = WEBHOOK_PATH.rstrip("/")

    app.router.add_post(webhook_base, bot.handle_webhook)
    app.router.add_post(
        webhook_base + "/receiveUpdate", bot.handle_webhook
    )
    app.router.add_post(
        webhook_base + "/receiveInlineMessage", bot.handle_webhook
    )
    app.router.add_post(
        webhook_base + "/receiveQuery", bot.handle_webhook
    )
    app.router.add_post(
        webhook_base + "/getSelectionItem", bot.handle_webhook
    )
    app.router.add_post(
        webhook_base + "/searchSelectionItems", bot.handle_webhook
    )

    runner = web.AppRunner(app)
    await runner.setup()

    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()

    print(f"Render server listening on port {PORT}")

    # حالا Webhook را به روبیکا معرفی می‌کنیم
    webhook_address = WEBHOOK_URL + webhook_base

    try:
        for endpoint_type in [
            "ReceiveUpdate",
            "ReceiveInlineMessage",
            "ReceiveQuery",
            "GetSelectionItem",
            "SearchSelectionItems",
        ]:
            response = await bot.update_bot_endpoints(
                webhook_address,
                endpoint_type
            )
            print(f"Webhook {endpoint_type}: {response}")

        print("MUSICYAB webhook setup finished")

        while True:
            await asyncio.sleep(60)

    finally:
        await runner.cleanup()
        await bot.stop()


if __name__ == "__main__":
    asyncio.run(main())
    
