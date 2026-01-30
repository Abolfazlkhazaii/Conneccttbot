import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums.parse_mode import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import config
from database.db_handler import db
from handlers import user_handlers, admin_handlers
from utils.helpers import reset_daily_limits_job

# تنظیمات لاگ
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/bot.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

async def main():
    """تابع اصلی اجرای ربات"""
    
    # اتصال به دیتابیس
    try:
        await db.connect()
        logger.info("✅ Database connected")
    except Exception as e:
        logger.error(f"❌ Failed to connect to database: {e}")
        return
    
    # ایجاد ربات و دیسپچر
    bot = Bot(token=config.BOT_TOKEN, parse_mode=ParseMode.MARKDOWN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # ثبت هندلرها
    dp.include_router(user_handlers.router)
    dp.include_router(admin_handlers.router)
    
    logger.info("✅ Bot started successfully")
    
    # اجرای ربات
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("❌ Bot stopped by user")
    except Exception as e:
        logger.error(f"❌ Bot crashed: {e}")