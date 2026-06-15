import os
from dotenv import load_dotenv

# .env faylni yuklash
load_dotenv()

# Xavfsizlik: Barcha muhim ma'lumotlar environment variables dan olinadi
BOT_TOKEN = os.getenv("BOT_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://anketabot.github.io/tanishuvweb/")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

# Xavfsizlik tekshiruvi
if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN environment variable topilmadi! .env faylni tekshiring.")
if not DATABASE_URL:
    raise ValueError("❌ DATABASE_URL environment variable topilmadi! .env faylni tekshiring.")
if not ADMIN_PASSWORD:
    raise ValueError("❌ ADMIN_PASSWORD environment variable topilmadi! .env faylni tekshiring.")
if len(ADMIN_PASSWORD) < 16:
    raise ValueError("❌ ADMIN_PASSWORD kamida 16 belgi bo'lishi kerak!")

# Guruh sozlamalari
GROUP_CHAT_ID = int(os.getenv("GROUP_CHAT_ID", "-1003888172359")) if os.getenv("GROUP_CHAT_ID") else None
GROUP_INVITE_LINK = os.getenv("GROUP_INVITE_LINK", "https://t.me/+HA4J8P7lht0zZTdi")