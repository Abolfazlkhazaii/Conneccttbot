# fix_env.py
import os

# حذف فایل .env اگر وجود دارد
if os.path.exists('.env'):
    os.remove('.env')
    print("🗑 Old .env file deleted")

# ایجاد فایل .env جدید با کدگذاری UTF-8
env_content = """BOT_TOKEN=your_bot_token_here
DB_HOST=localhost
DB_PORT=5432
DB_NAME=config_bot
DB_USER=postgres
DB_PASSWORD=postgres
ADMIN_IDS=5872278068
"""

with open('.env', 'w', encoding='utf-8') as f:
    f.write(env_content)

print("✅ .env file created with UTF-8 encoding")
print("\n📝 Please edit .env file and add your real bot token.")
print("💡 Get token from @BotFather on Telegram")

# نمایش محتوای فایل
print("\n📄 Current .env content:")
print("-" * 30)
with open('.env', 'r', encoding='utf-8') as f:
    print(f.read())
print("-" * 30)