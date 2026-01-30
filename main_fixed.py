# ایجاد فایل main_fixed.py
echo "import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    if not config.BOT_TOKEN:
        logger.error('❌ Bot token is not set!')
        return
    
    bot = Bot(token=config.BOT_TOKEN, parse_mode=ParseMode.MARKDOWN)
    dp = Dispatcher(storage=MemoryStorage())
    
    @dp.message(Command('start'))
    async def cmd_start(message: types.Message):
        keyboard = types.ReplyKeyboardMarkup(
            keyboard=[
                [types.KeyboardButton(text='📥 دریافت کانفیگ')],
                [types.KeyboardButton(text='📊 پروفایل من')]
            ],
            resize_keyboard=True
        )
        await message.answer(f'🎉 سلام {message.from_user.first_name}! ربات کار می‌کند.', reply_markup=keyboard)
    
    @dp.message(lambda message: message.text == '📥 دریافت کانفیگ')
    async def get_config(message: types.Message):
        await message.answer('📋 کانفیگ‌های موجود به زودی...')
    
    print('🤖 ربات در حال اجرا...')
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())" > main_fixed.py