"""
main.py — TG Music Bot WebApp Server

Запуск: python main.py
Запускает только сервер для Mini App (без polling бота)
"""

import os

from fastapi import FastAPI, Query, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

import yt_dlp
import uvicorn
import urllib.parse

# ============================================================
# КОНФИГУРАЦИЯ
# ============================================================

BOT_TOKEN = "8652708729:AAGSBN6gj2byqOaj9qF6oopwkx4MSVQ-jcs"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_HTML_PATH = os.path.join(BASE_DIR, "index.html")

# ============================================================
# FASTAPI СЕРВЕР
# ============================================================

app = FastAPI(title="TG Music Bot WebApp")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=HTMLResponse)
async def serve_index():
    return FileResponse(INDEX_HTML_PATH)


@app.get("/search")
async def search_music(q: str = Query(..., description="Название песни")):
    cookie_path = os.path.join(BASE_DIR, 'cookies.txt')

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(BASE_DIR, 'music', '%(id)s.%(ext)s'),
        'noplaylist': True,
        'quiet': True,
        'nocheckcertificate': True,
        'headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        },
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }

    if os.path.exists(cookie_path):
        ydl_opts['cookiefile'] = cookie_path

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{q} music", download=True)
            video = info['entries'][0]
            filename = f"{video['id']}.mp3"

            return {
                "status": "ok",
                "title": video['title'],
                "thumbnail": video.get('thumbnail'),
                "filename": filename,
                "url": f"/download/{filename}"
            }
    except Exception as e:
        return {"status": "error", "message": "YouTube заблокировал этот трек. Попробуйте другой!"}


@app.middleware("http")
async def add_ngrok_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["ngrok-skip-browser-warning"] = "true"
    return response


@app.get("/download/{filename}")
async def download_music(filename: str):
    file_path = os.path.join(BASE_DIR, "music", filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Файл еще не готов")

    friendly_name = urllib.parse.quote(filename)

    return FileResponse(
        path=file_path,
        media_type='audio/mpeg',
        filename=filename,
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{friendly_name}",
            "Accept-Ranges": "bytes"
        }
    )


# ============================================================
# ЗАПУСК
# ============================================================

if __name__ == "__main__":
    print("Server started at http://localhost:8080")
    uvicorn.run(app, host="0.0.0.0", port=8080)