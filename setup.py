#!/usr/bin/env python3
"""
اسکریپت راه‌اندازی اولیه ربات
"""

import asyncio
import sys
import os
from database.db_handler import db

async def setup_database():
    """راه‌اندازی اولیه دیتابیس"""
    print("🔧 در حال راه‌اندازی دیتابیس...")
    
    try:
        await db.connect()
        print("✅ دیتابیس راه‌اندازی شد.")
        
        # اضافه کردن ادمین اولیه
        admin_id = input("👑 لطفا آیدی عددی ادمین اصلی را وارد کنید: ")
        
        async with db.pool.acquire() as conn:
            # بررسی وجود کاربر
            user = await conn.fetchrow(
                "SELECT * FROM users WHERE user_id = $1",
                int(admin_id)
            )
            
            if not user:
                # ایجاد کاربر ادمین
                await conn.execute('''
                    INSERT INTO users (user_id, first_name, last_name, level, score)
                    VALUES ($1, $2, $3, $4, $5)
                ''', int(admin_id), "Admin", "User", 5, 1000)
                print(f"✅ کاربر ادمین {admin_id} ایجاد شد.")
            else:
                print(f"✅ کاربر ادمین {admin_id} از قبل وجود داشت.")
        
        print("\n🎉 راه‌اندازی با موفقیت انجام شد!")
        print("\n📝 مراحل بعدی:")
        print("1. فایل .env را با اطلاعات خود پر کنید")
        print("2. ربات را با دستور `python main.py` اجرا کنید")
        print("3. از پنل مدیریت با دستور /admin استفاده کنید")
        
    except Exception as e:
        print(f"❌ خطا در راه‌اندازی: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # بررسی فایل .env
    if not os.path.exists(".env"):
        print("⚠️ فایل .env پیدا نشد!")
        print("لطفا فایل .env.example را کپی کرده و اطلاعات خود را وارد کنید.")
        with open(".env.example", "w") as f:
            f.write("""# تنظیمات اجباری
BOT_TOKEN=your_bot_token_here

# تنظیمات دیتابیس
DB_HOST=localhost
DB_PORT=5432
DB_NAME=config_bot
DB_USER=postgres
DB_PASSWORD=your_password

# ادمین‌ها (آیدی عددی را با کاما جدا کنید)
ADMIN_IDS=123456789

# اختیاری
LOG_CHANNEL_ID=-1001234567890
CONFIG_CHANNEL_ID=-1000987654321
""")
        print("✅ فایل .env.example ایجاد شد.")
        sys.exit(0)
    
    asyncio.run(setup_database())