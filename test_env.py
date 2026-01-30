# test_env.py
import os
from dotenv import load_dotenv

load_dotenv()

print("🔍 Checking .env file...")
print("=" * 50)

# بررسی همه متغیرها
env_vars = [
    "BOT_TOKEN",
    "DB_HOST", 
    "DB_PORT",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
    "ADMIN_IDS"
]

for var in env_vars:
    value = os.getenv(var)
    if value:
        if var == "BOT_TOKEN":
            print(f"✅ {var}: {value[:15]}... (length: {len(value)})")
        else:
            print(f"✅ {var}: {value}")
    else:
        print(f"❌ {var}: NOT SET")

print("=" * 50)

# تست تبدیل ADMIN_IDS
admin_ids_str = os.getenv("ADMIN_IDS", "")
print(f"\n🔧 Testing ADMIN_IDS conversion:")
print(f"Raw value: '{admin_ids_str}'")

if admin_ids_str:
    try:
        admin_ids = [int(admin_id.strip()) for admin_id in admin_ids_str.split(",") if admin_id.strip().isdigit()]
        print(f"✅ Converted to list: {admin_ids}")
    except ValueError as e:
        print(f"❌ Error converting: {e}")
else:
    print("⚠️ ADMIN_IDS is empty")