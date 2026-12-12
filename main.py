
import os
import asyncio
from urllib.parse import quote_plus

from aiohttp import web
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
WEBHOOK_PATH = "/rubika/webhook"

if not TOKEN:
    raise RuntimeError("RUBIKA_BOT_TOKEN is missing")

bot = BotClient(TOKEN)


# =========================
# LOGGING MIDDLEWARE
# =========================

@bot.middleware()
async def log_updates(client, update, call_next):
    print(
        "MESSAGE RECEIVED:",
        getattr(update, "chat_id", "unknown"),
        flush=True
    )
    await call_next()


# =========================
# MESSAGE HANDLER
# =========================

@bot.on_update(filters.private)
async def handle_message(client, update):

    message = update.new_message

    if not message:
        return

    text = (message.text or "").strip()

    print("HANDLER STARTED:", text, flush=True)

    try:

        if text.lower() in ["/start", "start"]:

            await update.reply(
                "سلام رفیق! 👋🎵\n\n"
                "به موزیک‌یاب خوش اومدی!\n\n"
                "🔎 اسم آهنگ رو بفرست.\n"
                "🎤 اسم خواننده رو بفرست.\n"
                "📝 بخشی از متن ترانه رو بفرست.\n\n"
                "من لینک جست‌وجوی آهنگت رو آماده می‌کنم.\n\n"
                "❤️ MUSICYAB"
            )
            print("START REPLIED", flush=True)
            return

        if text.lower() in ["سلام", "سلام مشتی", "hi", "hello"]:

            await update.reply(
                "سلام رفیق! ❤️🎵\n"
                "اسم آهنگ یا خواننده رو بفرست."
            )
            return

        if not text:

            await update.reply(
                "لطفاً اسم آهنگ یا خواننده رو به صورت متن بفرست."
            )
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
        print("SEARCH REPLIED", flush=True)

    except Exception as error:
        print("MESSAGE ERROR:", repr(error), flush=True)


# =========================
# RENDER HEALTH CHECK
# =========================

async def health(request):
    return web.Response(text="MUSICYAB IS RUNNING!")


# =========================
# MAIN SERVER
# =========================

async def main():

    print("STARTING MUSICYAB...", flush=True)

    # Start Rubpy session
    await bot.start()

    # Create web server
    app = web.Application()
    app.router.add_get("/", health)

    routes = [
        "",
        "/receiveUpdate",
        "/receiveInlineMessage",
        "/receiveQuery",
        "/getSelectionItem",
        "/searchSelectionItems",
    ]

    for route in routes:
        app.router.add_post(
            WEBHOOK_PATH + route,
            bot.handle_webhook
        )

    runner = web.AppRunner(app)
    await runner.setup()

    site = web.TCPSite(
        runner,
        "0.0.0.0",
        PORT
    )

    # Open Render port BEFORE registering webhook
    await site.start()

    print("RENDER_PORT_OPEN:", PORT, flush=True)

    webhook_address = WEBHOOK_URL + WEBHOOK_PATH

    endpoint_types = [
        "ReceiveUpdate",
        "ReceiveInlineMessage",
        "ReceiveQuery",
        "GetSelectionItem",
        "SearchSelectionItems",
    ]

    # Retry webhook registration if Rubika API is unavailable
    while True:

        all_registered = True

        for endpoint_type in endpoint_types:

            try:

                result = await bot.update_bot_endpoints(
                    webhook_address,
                    endpoint_type
                )

                print(
                    "WEBHOOK_REGISTERED:",
                    endpoint_type,
                    result,
                    flush=True
                )

            except Exception as error:

                all_registered = False

                print(
                    "WEBHOOK_ERROR:",
                    endpoint_type,
                    repr(error),
                    flush=True
                )

        if all_registered:
            print("ALL_WEBHOOKS_REGISTERED", flush=True)
            break

        print(
            "RETRYING WEBHOOK REGISTRATION IN 30 SECONDS",
            flush=True
        )

        await asyncio.sleep(30)

    print("MUSICYAB IS READY!", flush=True)

    try:

        while True:
            await asyncio.sleep(60)

    finally:

        await runner.cleanup()
        await bot.stop()


if __name__ == "__main__":
    asyncio.run(main())
    
