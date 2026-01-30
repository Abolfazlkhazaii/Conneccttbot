# run_bot_with_proxy_simple.py
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.client.session.aiohttp import AiohttpSession

async def main():
    print("=" * 50)
    print("🤖 **ربات با پروکسی**")
    print("=" * 50)
    
    # پروکسی‌های عمومی برای تست
    proxy_list = [
        "http://103.83.232.122:80",
        "http://45.77.56.114:8080",
        "http://138.201.223.250:31288",
        None  # بدون پروکسی (آخرین تلاش)
    ]
    
    for i, proxy in enumerate(proxy_list, 1):
        try:
            print(f"\n🔧 تلاش {i}/{len(proxy_list)}: {proxy or 'بدون پروکسی'}")
            
            # ایجاد session با یا بدون پروکسی
            session = AiohttpSession(proxy=proxy) if proxy else None
            
            bot = Bot(
                token='8505664077:AAH9vkt3Ir-lR4doJAWwkTeKwZWNgqba4Cs',
                session=session
            )
            
            dp = Dispatcher()
            
            @dp.message(Command("start"))
            async def start(message: types.Message):
                await message.answer("🎉 **ربات وصل شد!**\n\n🤖 ربات مدیریت کانفیگ فعال است.")
            
            @dp.message(Command("help"))
            async def help_cmd(message: types.Message):
                await message.answer("🆘 **راهنما:**\n/start - شروع\n/help - راهنما\n\nربات تست پروکسی")
            
            @dp.message()
            async def echo(message: types.Message):
                await message.answer(f"📝 شما: {message.text}")
            
            print("✅ در حال اتصال...")
            await dp.start_polling(bot)
            break  # اگر موفق شد، ادامه نده
            
        except Exception as e:
            error_msg = str(e)
            if "Cannot connect to host" in error_msg:
                print(f"❌ پروکسی کار نکرد: ارتباط برقرار نشد")
            elif "timeout" in error_msg.lower():
                print(f"❌ پروکسی کار نکرد: timeout")
            else:
                print(f"❌ خطا: {error_msg[:50]}...")
            
            continue
    
    print("\n💡 همه پروکسی‌ها تست شدند.")
    print("اگر وصل نشدی، VPN را روشن کن.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⏹ متوقف شد")
    except Exception as e:
        print(f"\n❌ خطای کلی: {e}")