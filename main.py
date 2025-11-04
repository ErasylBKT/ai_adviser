import asyncio
import logging
from aiogram import Bot, Dispatcher, exceptions
from app.handlers import router
from app.config import TOKEN

async def main():
    bot = Bot(TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Bot turned off')
