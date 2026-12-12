
import os
import logging
import asyncio
from urllib.parse import quote_plus, quote

import aiohttp
from rubpy.bot import BotClient, filters

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("RUBIKA_BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("RUBIKA_BOT_TOKEN is missing!")

app = BotClient(TOKEN, rate_limit=0.5, parse_mode=None)

HEADERS = {
    "User-Agent": "MusicYabBot/1.0 (Rubika Music Search Bot)"
}


async def search_tracks(query):
    url = "https://lrclib.net/api/search"

    timeout = aiohttp.ClientTimeout(total=15)

    try:
        async with aiohttp.ClientSession(
            headers=HEADERS,
            timeout=timeout
        ) as session:

            async with session.get(
                url,
                params={"q": query}
            ) as response:

                if response.status == 429:
                    return []

                if response.status != 200:
                    return []

                data = await response.json()

                return data[:5] if isinstance(data, list) else []

    except Exception:
        logging.exception("Music search failed")
        return []


def music_links(query):
    q = quote_plus(query)

    return (
        "🎧 لینک‌های جست‌وجوی موسیقی:\n\n"
        f"▶️ YouTube Music:\n"
        f"https://music.youtube.com/search?q={q}\n\n"
        f"🎵 Spotify:\n"
        f"https://open.spotify.com/search/{quote(query)}\n\n"
        f"🎼 SoundCloud:\n"
        f"https://soundcloud.com/search?q={q}\n\n"
        f"💿 Bandcamp:\n"
        f"https://bandcamp.com/search?q={q}\n\n"
        f"🍎 Apple Music:\n"
        f"https://music.apple.com/us/search?term={q}"
    )


def lyrics_search_link(query):
    q = quote_plus('"' + query + '" lyrics')

    return (
        "🔎 جست‌وجوی عبارت در متن آهنگ:\n"
        f"https://www.google.com/search?q={q}"
    )


def format_results(results):
    if not results:
        return "اطلاعات آهنگ در پایگاه متن ترانه پیدا نشد."

    output = "🎶 آهنگ‌های پیدا شده:\n\n"

    for index, track in enumerate(results, 1):
        title = track.get("trackName", "Unknown")
        artist = track.get("artistName", "Unknown")
        album = track.get("albumName", "Unknown")

        output += (
            f"{index}. {title}\n"
            f"👤 خواننده: {artist}\n"
            f"💿 آلبوم: {album}\n\n"
        )

    return output


@app.on_update(filters.private)
async def handle_message(client, update):

    message = update.new_message

    if not message:
        return

    text = (message.text or "").strip()

    if not text:
        if message.file:
            await update.reply(
                "🎧 فایل دریافت شد!\n"
                "تشخیص خودکار ویس و ویدیو هنوز فعال نشده است."
            )
        return

    if text == "/start":
        await update.reply(
            "🎵 به موزیک‌یاب خوش آمدی!\n\n"
            "اسم آهنگ یا خواننده را بفرست.\n\n"
            "برای جست‌وجوی متن آهنگ:\n"
            "/lyrics چند کلمه از ترانه\n\n"
            "برای جست‌وجوی معمولی:\n"
            "/search اسم آهنگ یا خواننده"
        )
        return

    if text == "/help":
        await update.reply(
            "🎵 راهنمای موزیک‌یاب\n\n"
            "/search نام آهنگ یا خواننده\n"
            "/lyrics بخشی از متن ترانه\n\n"
            "همچنین می‌توانی نام آهنگ را مستقیم بفرستی."
        )
        return

    if text.startswith("/lyrics "):
        query = text[8:].strip()

        if not query:
            await update.reply("چند کلمه از متن آهنگ را بنویس.")
            return

        await update.reply(
            lyrics_search_link(query) +
            "\n\nاین لینک برای جست‌وجوی عبارت در وب است."
        )
        return

    if text.startswith("/search "):
        query = text[8:].strip()
    else:
        query = text

    if not query:
        await update.reply("نام آهنگ یا خواننده را بنویس.")
        return

    await update.reply("🔍 در حال جست‌وجوی موسیقی...")

    results = await search_tracks(query)

    response = (
        format_results(results)
        + "\n"
        + music_links(query)
        + "\n\n"
        + "📌 لینک دانلود مستقیم فقط در منابعی "
          "ارائه می‌شود که صاحب اثر اجازه دانلود داده باشد."
    )

    await update.reply(response)


logging.info("MUSIC YAB is starting...")

app.run()
