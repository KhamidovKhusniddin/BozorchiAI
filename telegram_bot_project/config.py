import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
CEREBRAS_API_KEY = os.getenv("CEREBRAS_API_KEY", "").strip()
CARD_NUMBER = os.getenv("CARD_NUMBER", "4916 **** **** ****").strip()

if not BOT_TOKEN or (not GEMINI_API_KEY and not CEREBRAS_API_KEY):
    print("Xatolik: API kalitlari .env faylida ko'rsatilmagan!")
