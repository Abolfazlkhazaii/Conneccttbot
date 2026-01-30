import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

async def main():
    bot = Bot(token='8505664077:AAH9vkt3Ir-lR4doJAWwkTeKwZWNgqba4Cs')
    dp = Dispatcher()
    
    @dp.message(Command('start'))
    async def start(message: types.Message):
        await message.answer('🤖 سلام! ربات کار می‌کند')
    
    print('ربات شروع شد...')
    await dp.start_polling(bot)

asyncio.run(main())