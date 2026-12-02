import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, WebAppInfo
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import BOT_TOKEN, APP_URL

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def start(message: Message):

    keyboard = InlineKeyboardBuilder()

    keyboard.button(
        text="🛍 Открыть LIQWWAPL",
        web_app=WebAppInfo(url=APP_URL)
    )

    await message.answer(
        "Добро пожаловать в LIQWWAPL!\n\n"
        "Выбирай бренд, вкус и количество.",
        reply_markup=keyboard.as_markup()
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
