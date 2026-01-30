# run_bot_complete.py
import asyncio
import logging
import json
import os
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, StateFilter
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# ==================== تنظیمات ====================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# توکن ربات تو - از فایل .env می‌خوانیم یا مستقیم می‌ذاریم
try:
    from dotenv import load_dotenv
    load_dotenv()
    BOT_TOKEN = os.getenv("BOT_TOKEN", "8505664077:AAH9vkt3Ir-lR4doJAWwkTeKwZWNgqba4Cs")
except:
    BOT_TOKEN = "8505664077:AAH9vkt3Ir-lR4doJAWwkTeKwZWNgqba4Cs"

ADMIN_IDS = [5872278068]  # آیدی خودت

# ==================== کلاس دیتابیس ====================
class Database:
    def __init__(self):
        self.data_dir = "data"
        os.makedirs(self.data_dir, exist_ok=True)
        
        self.users_file = os.path.join(self.data_dir, "users.json")
        self.configs_file = os.path.join(self.data_dir, "configs.json")
        
        self.load_data()
    
    def load_data(self):
        if os.path.exists(self.users_file):
            with open(self.users_file, 'r', encoding='utf-8') as f:
                self.users = json.load(f)
        else:
            self.users = {}
        
        if os.path.exists(self.configs_file):
            with open(self.configs_file, 'r', encoding='utf-8') as f:
                self.configs = json.load(f)
        else:
            # داده‌های نمونه
            self.configs = [
                {
                    "id": 1,
                    "name": "سرور VIP آلمان",
                    "country": "آلمان",
                    "type": "vmess",
                    "ping": 85,
                    "speed": 100,
                    "is_vip": True,
                    "is_special": True,
                    "download_count": 0,
                    "rating": 4.5,
                    "created_at": "2024-01-30"
                },
                {
                    "id": 2,
                    "name": "سرور پرسرعت ترکیه",
                    "country": "ترکیه",
                    "type": "vless",
                    "ping": 65,
                    "speed": 150,
                    "is_vip": False,
                    "is_special": True,
                    "download_count": 0,
                    "rating": 4.2,
                    "created_at": "2024-01-30"
                },
                {
                    "id": 3,
                    "name": "سرور آمریکا",
                    "country": "آمریکا",
                    "type": "trojan",
                    "ping": 120,
                    "speed": 80,
                    "is_vip": False,
                    "is_special": False,
                    "download_count": 0,
                    "rating": 3.8,
                    "created_at": "2024-01-30"
                }
            ]
            self.save_configs()
    
    def save_users(self):
        with open(self.users_file, 'w', encoding='utf-8') as f:
            json.dump(self.users, f, ensure_ascii=False, indent=2)
    
    def save_configs(self):
        with open(self.configs_file, 'w', encoding='utf-8') as f:
            json.dump(self.configs, f, ensure_ascii=False, indent=2)
    
    def get_user(self, user_id: int):
        return self.users.get(str(user_id))
    
    def create_user(self, user_id: int, username: str, first_name: str):
        self.users[str(user_id)] = {
            "id": user_id,
            "username": username,
            "first_name": first_name,
            "level": 1,
            "score": 0,
            "daily_downloads": 0,
            "total_downloads": 0,
            "created_at": datetime.now().isoformat(),
            "last_active": datetime.now().isoformat(),
            "is_banned": False
        }
        self.save_users()
    
    def update_user_active(self, user_id: int):
        user = self.get_user(user_id)
        if user:
            user["last_active"] = datetime.now().isoformat()
            self.save_users()
    
    def add_config(self, config_data: dict):
        config_id = len(self.configs) + 1
        config_data["id"] = config_id
        config_data["download_count"] = 0
        config_data["rating"] = 0.0
        config_data["rating_count"] = 0
        config_data["created_at"] = datetime.now().isoformat()
        
        self.configs.append(config_data)
        self.save_configs()
        return config_data
    
    def get_configs_by_country(self, country: str):
        return [c for c in self.configs if c["country"] == country]
    
    def get_vip_configs(self):
        return [c for c in self.configs if c["is_vip"]]
    
    def get_special_configs(self):
        return [c for c in self.configs if c["is_special"]]

db = Database()

# ==================== States ====================
class ConfigStates(StatesGroup):
    waiting_for_config = State()
    waiting_for_name = State()
    waiting_for_country = State()

# ==================== کیبوردها ====================
def get_main_keyboard():
    return types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="📥 دریافت کانفیگ")],
            [types.KeyboardButton(text="📤 ارسال کانفیگ")],
            [types.KeyboardButton(text="📊 پروفایل من")],
            [types.KeyboardButton(text="🏆 کانفیگ‌های ویژه")]
        ],
        resize_keyboard=True
    )

def get_country_keyboard():
    return types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="🇩🇪 آلمان"), types.KeyboardButton(text="🇹🇷 ترکیه")],
            [types.KeyboardButton(text="🇺🇸 آمریکا"), types.KeyboardButton(text="🇳🇱 هلند")],
            [types.KeyboardButton(text="🔙 منوی اصلی")]
        ],
        resize_keyboard=True
    )

def get_config_type_keyboard():
    return types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="VMess"), types.KeyboardButton(text="VLESS")],
            [types.KeyboardButton(text="Trojan"), types.KeyboardButton(text="Shadowsocks")],
            [types.KeyboardButton(text="🔙 بازگشت")]
        ],
        resize_keyboard=True
    )

# ==================== تابع اصلی ====================
async def main():
    print("=" * 60)
    print("🤖 **ربات مدیریت کانفیگ و پروکسی**")
    print("🚀 **نسخه کامل - آماده اجرا**")
    print(f"🔑 توکن: {BOT_TOKEN[:15]}...")
    print(f"👑 ادمین: {ADMIN_IDS}")
    print("=" * 60)
    
    bot = Bot(token=BOT_TOKEN, parse_mode=ParseMode.MARKDOWN)
    dp = Dispatcher(storage=MemoryStorage())
    
    # ========== START COMMAND ==========
    @dp.message(Command("start"))
    async def cmd_start(message: types.Message):
        user_id = message.from_user.id
        user = db.get_user(user_id)
        
        if not user:
            db.create_user(
                user_id=user_id,
                username=message.from_user.username,
                first_name=message.from_user.first_name
            )
            welcome = f"""🎉 **به ربات کانفیگ خوش آمدید!**

👋 سلام {message.from_user.first_name}
✅ ثبت‌نام شما انجام شد.

📌 **امکانات ربات:**
• 📥 دریافت کانفیگ‌های مختلف
• 📤 ارسال کانفیگ (۳۰ امتیاز)
• 🏆 کانفیگ‌های ویژه
• ⭐ سیستم امتیاز و سطح

📊 **وضعیت شما:**
🎯 سطح: ۱ | ⭐ امتیاز: ۰
📥 دانلود روزانه: ۰/۵

💡 از منوی پایین استفاده کنید."""
        else:
            db.update_user_active(user_id)
            welcome = f"""👋 **سلام {message.from_user.first_name}!**

📊 **وضعیت شما:**
🎯 سطح: {user['level']} | ⭐ امتیاز: {user['score']}
📥 دانلود امروز: {user['daily_downloads']}/۵

💡 از منوی پایین استفاده کنید."""
        
        await message.answer(welcome, reply_markup=get_main_keyboard())
    
    # ========== دریافت کانفیگ ==========
    @dp.message(lambda message: message.text == "📥 دریافت کانفیگ")
    async def get_config_handler(message: types.Message):
        user = db.get_user(message.from_user.id)
        if not user:
            await message.answer("❌ لطفا اول /start رو بفرستید.")
            return
        
        if user["daily_downloads"] >= 5 and user["level"] < 3:
            await message.answer("""
❌ **محدودیت روزانه!**

شما امروز ۵ کانفیگ دریافت کرده‌اید.

💡 برای افزایش محدودیت:
• دوستان خود را دعوت کنید
• سطح کاربری خود را افزایش دهید
• فردا مجدداً تلاش کنید
""")
            return
        
        await message.answer(
            "🌍 **لطفا کشور مورد نظر را انتخاب کنید:**",
            reply_markup=get_country_keyboard()
        )
    
    # ========== انتخاب کشور ==========
    @dp.message(lambda message: message.text in ["🇩🇪 آلمان", "🇹🇷 ترکیه", "🇺🇸 آمریکا", "🇳🇱 هلند"])
    async def select_country_handler(message: types.Message):
        country = message.text.split(" ")[1]
        configs = db.get_configs_by_country(country)
        
        if not configs:
            await message.answer(f"""
❌ **کانفیگ یافت نشد!**

برای کشور {country} کانفیگی موجود نیست.

💡 کشور دیگری انتخاب کنید یا بعداً بررسی کنید.
""", reply_markup=get_main_keyboard())
            return
        
        response = f"📋 **کانفیگ‌های {country}**\n\n"
        for config in configs[:5]:  # فقط ۵ تا اول
            vip = "💎 " if config["is_vip"] else ""
            special = "⭐ " if config["is_special"] else ""
            response += f"{vip}{special}{config['name']}\n"
            response += f"🔧 {config['type']} | 🏓 {config['ping']}ms\n"
            response += f"📥 {config['download_count']} دانلود | ⭐ {config['rating']}/5\n\n"
        
        response += f"📊 تعداد کل: {len(configs)} کانفیگ\n"
        response += "🔽 برای دریافت، شماره کانفیگ را بفرستید (۱-۵)"
        
        await message.answer(response)
    
    # ========== پروفایل کاربر ==========
    @dp.message(lambda message: message.text == "📊 پروفایل من")
    async def profile_handler(message: types.Message):
        user = db.get_user(message.from_user.id)
        if not user:
            await message.answer("❌ لطفا اول /start رو بفرستید.")
            return
        
        profile = f"""
👤 **پروفایل کاربری**

📛 نام: {user['first_name']}
🏷 یوزرنیم: @{user.get('username', 'ندارد')}
🆔 آیدی: `{user['id']}`
🎯 سطح: {user['level']}
⭐ امتیاز: {user['score']}

📊 **آمار:**
📥 دانلود امروز: {user['daily_downloads']}/۵
📈 کل دانلودها: {user['total_downloads']}
📅 عضویت: {user['created_at'][:10]}

💡 برای افزایش سطح به {100 * user['level']} امتیاز نیاز دارید.
"""
        await message.answer(profile)
    
    # ========== ارسال کانفیگ ==========
    @dp.message(lambda message: message.text == "📤 ارسال کانفیگ")
    async def upload_config_handler(message: types.Message, state: FSMContext):
        await message.answer("""
📤 **ارسال کانفیگ جدید**

لطفا لینک کانفیگ خود را ارسال کنید.

✅ **فرمت‌های پشتیبانی شده:**
• vmess://...
• vless://...
• trojan://...
• ss://...

⚠️ **توجه:**
• کانفیگ‌های معتبر ۳۰ امتیاز دارند
• پس از تایید ادمین در دسترس قرار می‌گیرند

🔙 برای لغو: /cancel
""")
        await state.set_state(ConfigStates.waiting_for_config)
    
    @dp.message(ConfigStates.waiting_for_config)
    async def process_config_link(message: types.Message, state: FSMContext):
        config_link = message.text.strip()
        
        # بررسی ساده
        if not any(proto in config_link for proto in ["vmess://", "vless://", "trojan://", "ss://"]):
            await message.answer("❌ لینک نامعتبر! فرمت صحیح را وارد کنید.")
            return
        
        await state.update_data(config_link=config_link)
        await message.answer("🔤 **لطفا یک نام برای کانفیگ انتخاب کنید:**\nمثال: سرور پرسرعت آلمان")
        await state.set_state(ConfigStates.waiting_for_name)
    
    @dp.message(ConfigStates.waiting_for_name)
    async def process_config_name(message: types.Message, state: FSMContext):
        if len(message.text) > 100:
            await message.answer("❌ نام کانفیگ نباید بیشتر از ۱۰۰ کاراکتر باشد.")
            return
        
        await state.update_data(config_name=message.text)
        await message.answer("🌍 **کشور سرور را انتخاب کنید:**", reply_markup=get_country_keyboard())
        await state.set_state(ConfigStates.waiting_for_country)
    
    @dp.message(ConfigStates.waiting_for_country)
    async def process_config_country(message: types.Message, state: FSMContext):
        if message.text == "🔙 منوی اصلی":
            await state.clear()
            await message.answer("🔙 به منوی اصلی بازگشتید.", reply_markup=get_main_keyboard())
            return
        
        if message.text not in ["🇩🇪 آلمان", "🇹🇷 ترکیه", "🇺🇸 آمریکا", "🇳🇱 هلند"]:
            await message.answer("❌ لطفا از دکمه‌های کیبورد استفاده کنید.")
            return
        
        country = message.text.split(" ")[1]
        data = await state.get_data()
        
        # ذخیره کانفیگ
        config_data = {
            "name": data["config_name"],
            "link": data["config_link"],
            "country": country,
            "type": "vmess",
            "ping": 100,
            "speed": 50,
            "is_vip": False,
            "is_special": False,
            "created_by": message.from_user.id
        }
        
        config = db.add_config(config_data)
        
        # افزایش امتیاز کاربر
        user = db.get_user(message.from_user.id)
        if user:
            user["score"] += 30
            db.save_users()
        
        await message.answer(f"""
✅ **کانفیگ با موفقیت اضافه شد!**

🏷 نام: {config['name']}
🌍 کشور: {config['country']}
🔧 نوع: {config['type']}
🆔 شناسه: {config['id']}

⭐ **۳۰ امتیاز** به حساب شما اضافه شد.
🔍 کانفیگ شما پس از تایید ادمین در دسترس قرار می‌گیرد.

🔙 بازگشت به منوی اصلی
""", reply_markup=get_main_keyboard())
        
        await state.clear()
    
    # ========== کانفیگ‌های ویژه ==========
    @dp.message(lambda message: message.text == "🏆 کانفیگ‌های ویژه")
    async def special_configs_handler(message: types.Message):
        user = db.get_user(message.from_user.id)
        if not user:
            await message.answer("❌ لطفا اول /start رو بفرستید.")
            return
        
        if user["level"] < 3:
            await message.answer(f"""
🔒 **دسترسی محدود!**

برای دسترسی به کانفیگ‌های ویژه نیاز به سطح ۳ دارید.
سطح فعلی شما: {user['level']}

💡 برای افزایش سطح:
• دوستان خود را دعوت کنید (+۵۰ امتیاز)
• کانفیگ معتبر ارسال کنید (+۳۰ امتیاز)
• روزانه از ربات استفاده کنید (+۱۰ امتیاز)

📊 امتیاز فعلی شما: {user['score']}
🎯 امتیاز مورد نیاز برای سطح ۳: ۳۰۰
""")
            return
        
        special_configs = db.get_special_configs()
        if not special_configs:
            await message.answer("🏆 در حال حاضر کانفیگ ویژه‌ای موجود نیست.")
            return
        
        response = "🏆 **کانفیگ‌های ویژه**\n\n"
        for config in special_configs[:3]:
            response += f"💎 {config['name']}\n"
            response += f"🌍 {config['country']} | 🏓 {config['ping']}ms\n"
            response += f"🚀 سرعت: {config['speed']}Mbps\n\n"
        
        response += f"📊 تعداد: {len(special_configs)} کانفیگ ویژه"
        await message.answer(response)
    
    # ========== HELP COMMAND ==========
    @dp.message(Command("help"))
    async def cmd_help(message: types.Message):
        help_text = """
🆘 **راهنمای ربات کانفیگ**

🔸 **دستورات متنی:**
/start - شروع کار با ربات
/help - این راهنما
/admin - پنل مدیریت (برای ادمین‌ها)
/id - نمایش آیدی شما
/ping - بررسی وضعیت ربات

🔸 **منوی اصلی:**
📥 دریافت کانفیگ - دریافت کانفیگ‌های مختلف
📤 ارسال کانفیگ - اشتراک‌گذاری کانفیگ خود
📊 پروفایل من - مشاهده اطلاعات کاربری
🏆 کانفیگ‌های ویژه - کانفیگ‌های مخصوص کاربران ویژه

🔸 **سیستم امتیاز:**
• دعوت دوستان: +۵۰ امتیاز
• ارسال کانفیگ: +۳۰ امتیاز
• استفاده روزانه: +۱۰ امتیاز
• رای دادن: +۵ امتیاز

🤖 **ربات مدیریت کانفیگ و پروکسی**
"""
        await message.answer(help_text)
    
    # ========== ADMIN COMMAND ==========
    @dp.message(Command("admin"))
    async def cmd_admin(message: types.Message):
        if message.from_user.id not in ADMIN_IDS:
            await message.answer("❌ دسترسی denied!")
            return
        
        admin_text = f"""
👑 **پنل مدیریت**

👋 سلام ادمین {message.from_user.first_name}

📊 **آمار ربات:**
• 👥 کاربران: {len(db.users)}
• ⚙️ کانفیگ‌ها: {len(db.configs)}
• 📥 کل دانلودها: {sum(c['download_count'] for c in db.configs)}

🔧 **عملیات سریع:**
• مشاهده کاربران
• مدیریت کانفیگ‌ها
• تنظیمات سیستم

💡 پنل مدیریت کامل به زودی اضافه خواهد شد.
"""
        await message.answer(admin_text)
    
    # ========== ID COMMAND ==========
    @dp.message(Command("id"))
    async def cmd_id(message: types.Message):
        await message.answer(f"🆔 **آیدی شما:** `{message.from_user.id}`")
    
    # ========== PING COMMAND ==========
    @dp.message(Command("ping"))
    async def cmd_ping(message: types.Message):
        await message.answer("🏓 **پونگ!**\n\nربات به درستی کار می‌کند.")
    
    # ========== CANCEL COMMAND ==========
    @dp.message(Command("cancel"))
    async def cmd_cancel(message: types.Message, state: FSMContext):
        current_state = await state.get_state()
        if current_state is None:
            await message.answer("⚠️ هیچ عملیاتی در حال اجرا نیست.")
            return
        
        await state.clear()
        await message.answer("❌ عملیات لغو شد.", reply_markup=get_main_keyboard())
    
    # ========== بازگشت به منوی اصلی ==========
    @dp.message(lambda message: message.text == "🔙 منوی اصلی")
    async def back_to_main(message: types.Message):
        await message.answer("🔙 به منوی اصلی بازگشتید.", reply_markup=get_main_keyboard())
    
    # ========== هندلر پیش‌فرض ==========
    @dp.message()
    async def fallback_handler(message: types.Message):
        if message.text:
            # اگر عدد فرستاد (مثلاً شماره کانفیگ)
            if message.text.isdigit():
                num = int(message.text)
                if 1 <= num <= 5:
                    user = db.get_user(message.from_user.id)
                    if user:
                        user["daily_downloads"] += 1
                        user["total_downloads"] += 1
                        user["score"] += 5
                        db.save_users()
                    
                    await message.answer(f"✅ کانفیگ شماره {num} برای شما ارسال شد.\n\n⚠️ این یک نسخه نمایشی است.")
                else:
                    await message.answer("❌ شماره نامعتبر. لطفا عدد بین ۱ تا ۵ وارد کنید.")
            else:
                await message.answer(f"📝 شما نوشتید: `{message.text}`\n\n💡 از منوی ربات استفاده کنید.")
    
    # ========== شروع ربات ==========
    print("\n" + "=" * 60)
    print("✅ ربات آماده است!")
    print("📱 به تلگرام بروید و /start را بفرستید")
    print("⏳ در حال اجرا...")
    print("=" * 60)
    
    try:
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        print("\n⏹ ربات متوقف شد")
    except Exception as e:
        print(f"\n❌ خطا: {e}")

# ==================== اجرای ربات ====================
if __name__ == "__main__":
    asyncio.run(main())