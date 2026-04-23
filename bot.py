"""
bot.py — Telegram Bot Polling

Запуск: python bot.py
Запускает только polling бота (отдельным процессом)
"""

import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

BOT_TOKEN = "8652708729:AAGSBN6gj2byqOaj9qF6oopwkx4MSVQ-jcs"
WEBAPP_URL = "https://poach-dormitory-divisible.ngrok-free.dev"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Открыть плеер 🎵",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ]
        ]
    )

    await message.answer(
        "Привет! 👋\n\nЯ — музыкальный бот.\nНажми кнопку ниже, чтобы открыть плеер:",
        reply_markup=keyboard,
    )


@dp.message()
async def any_message(message: types.Message):
    global WEBAPP_URL
    if message.text.startswith("/seturl "):
        new_url = message.text.replace("/seturl ", "").strip()
        if new_url.startswith("http"):
            WEBAPP_URL = new_url
            await message.answer(f"✅ URL обновлён: {WEBAPP_URL}")
        else:
            await message.answer("❌ URL должен начинаться с http:// или https://")
    else:
        await message.answer("Нажми /start чтобы открыть плеер")


async def main():
    print(f"Bot started! URL: {WEBAPP_URL}")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())