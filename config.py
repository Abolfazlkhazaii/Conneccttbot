# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # توکن ربات
    BOT_TOKEN = os.getenv("8505664077:AAH9vkt3Ir-lR4doJAWwkTeKwZWNgqba4Cs", "").strip()
    
    # دیتابیس PostgreSQL
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "5432")
    DB_NAME = os.getenv("DB_NAME", "config_bot")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
    
    # تنظیمات ادمین‌ها
    admin_ids_str = os.getenv("ADMIN_IDS", "").strip()
    ADMIN_IDS = []
    if admin_ids_str:
        try:
            # حذف فاصله‌ها و تبدیل به لیست
            admin_ids_list = admin_ids_str.split(",")
            ADMIN_IDS = [int(admin_id.strip()) for admin_id in admin_ids_list if admin_id.strip().isdigit()]
        except (ValueError, AttributeError) as e:
            ADMIN_IDS = []
            print(f"⚠️ Warning: Error parsing ADMIN_IDS: {e}")
    
    # تنظیمات عمومی
    DEFAULT_USER_LEVEL = 1
    DAILY_CONFIG_LIMIT = 5
    MAX_CONFIGS_PER_USER = 10
    
    # کانال‌های تلگرام (اختیاری)
    LOG_CHANNEL_ID = os.getenv("LOG_CHANNEL_ID", "")
    CONFIG_CHANNEL_ID = os.getenv("CONFIG_CHANNEL_ID", "")

config = Config()

# نمایش اطلاعات برای دیباگ
if __name__ == "__main__":
    print("🔧 Config Check:")
    print(f"✅ BOT_TOKEN: {config.BOT_TOKEN[:15]}..." if config.BOT_TOKEN else "❌ BOT_TOKEN: Not set")
    print(f"✅ ADMIN_IDS: {config.ADMIN_IDS}")
    print(f"✅ DB_NAME: {config.DB_NAME}")