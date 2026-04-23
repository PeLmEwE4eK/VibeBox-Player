import yt_dlp
import asyncio
import os

# Создаём папку для музыки, если её нет
if not os.path.exists('music'):
    os.makedirs('music')


async def search_and_get_url(query):
    search_query = f"ytsearch1:{query}"
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'music/%(id)s.%(ext)s',  # Сохраняем под ID видео
        'noplaylist': True,
        'quiet': True,
        'force_generic_extractor': False,
        'nocheckcertificate': True,
        'headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        },
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }

    # Подключаем cookies.txt, если файл существует
    if os.path.exists('cookies.txt'):
        ydl_opts['cookiefile'] = 'cookies.txt'

    def _download():
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(search_query, download=True)  # download=True ОБЯЗАТЕЛЬНО
            return info

    # Скачиваем в отдельном потоке (чтобы не блокировать event loop)
    info = await asyncio.to_thread(_download)

    video = info['entries'][0]
    file_name = f"{video['id']}.mp3"

    return {
        'title': video.get('title'),
        'thumbnail': video.get('thumbnail'),
        'url': f"/download/{file_name}",  # Ссылка на наш сервер, а не на YouTube
    }
