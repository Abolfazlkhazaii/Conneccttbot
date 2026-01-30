# check_encoding.py
import os

print("🔍 Checking .env file encoding...")

if not os.path.exists('.env'):
    print("❌ .env file not found!")
    exit(1)

# تست کدگذاری‌های مختلف
encodings = ['utf-8', 'utf-8-sig', 'cp1252', 'cp1256', 'iso-8859-1']

for encoding in encodings:
    try:
        with open('.env', 'r', encoding=encoding) as f:
            content = f.read()
        print(f"✅ Can read with {encoding}")
        
        # نمایش چند خط اول
        lines = content.split('\n')
        print(f"   First line: {lines[0][:30]}...")
        break
    except UnicodeDecodeError:
        print(f"❌ Cannot read with {encoding}")

print("\n📄 Full content:")
print("-" * 40)
try:
    with open('.env', 'r', encoding='utf-8') as f:
        print(f.read())
except:
    with open('.env', 'r', encoding='utf-8-sig') as f:
        print(f.read())
print("-" * 40)