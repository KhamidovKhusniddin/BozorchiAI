import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            phone TEXT,
            telegram_link TEXT,
            instagram_link TEXT,
            plan TEXT DEFAULT 'none',
            daily_count INTEGER DEFAULT 0,
            total_history INTEGER DEFAULT 0,
            last_reset TEXT DEFAULT '2000-01-01',
            expiry_date TEXT,
            lang TEXT DEFAULT 'uz',
            status TEXT DEFAULT 'active',
            pending_plan TEXT,
            is_admin INTEGER DEFAULT 0,
            connected_channel TEXT
        )
    """)
    
    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cursor.fetchall()]
    
    if 'total_history' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN total_history INTEGER DEFAULT 0")
    if 'status' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN status TEXT DEFAULT 'active'")
    if 'lang' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN lang TEXT DEFAULT 'uz'")
    if 'plan' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN plan TEXT DEFAULT 'none'")
    if 'daily_count' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN daily_count INTEGER DEFAULT 0")
    if 'pending_plan' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN pending_plan TEXT")
    if 'is_admin' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER DEFAULT 0")
    if 'connected_channel' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN connected_channel TEXT")
    
    conn.commit()
    conn.close()

def get_user(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user

def save_user(user_id, phone=None, telegram_link=None, instagram_link=None, lang=None, connected_channel=None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    if phone: cursor.execute("UPDATE users SET phone = ? WHERE user_id = ?", (phone, user_id))
    if telegram_link: cursor.execute("UPDATE users SET telegram_link = ? WHERE user_id = ?", (telegram_link, user_id))
    if instagram_link: cursor.execute("UPDATE users SET instagram_link = ? WHERE user_id = ?", (instagram_link, user_id))
    if lang: cursor.execute("UPDATE users SET lang = ? WHERE user_id = ?", (lang, user_id))
    if connected_channel: cursor.execute("UPDATE users SET connected_channel = ? WHERE user_id = ?", (connected_channel, user_id))
    conn.commit()
    conn.close()

def set_pending_plan(user_id, plan):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET pending_plan = ? WHERE user_id = ?", (plan, user_id))
    conn.commit()
    conn.close()

def get_admins():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users WHERE is_admin = 1")
    admins = [r[0] for r in cursor.fetchall()]
    conn.close()
    return admins

def set_admin(user_id, status=1):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_admin = ? WHERE user_id = ?", (status, user_id))
    conn.commit()
    conn.close()

def update_subscription(user_id, plan, expiry_date=None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET plan = ?, expiry_date = ?, pending_plan = NULL WHERE user_id = ?", (plan, expiry_date, user_id))
    conn.commit()
    conn.close()

def increment_and_check_limit(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("SELECT plan, daily_count, last_reset, expiry_date, lang, status, total_history FROM users WHERE user_id = ?", (user_id,))
    user_info = cursor.fetchone()
    
    if not user_info:
        conn.close()
        return False, "User Error"
        
    plan, count, last_reset, expiry, lang, status, total = user_info
    
    if status == 'banned':
        conn.close()
        return False, "❗️ Hisobingiz bloklangan."

    # 1. Trial: First 5 ads are free
    if total < 5:
        cursor.execute("UPDATE users SET total_history = total_history + 1, daily_count = daily_count + 1 WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()
        return True, ""

    # 2. Check Expiry
    if expiry and datetime.strptime(expiry, '%Y-%m-%d %H:%M:%S') < datetime.now():
        cursor.execute("UPDATE users SET plan = 'none', expiry_date = NULL WHERE user_id = ?", (user_id,))
        plan = 'none'

    # 3. If trial ended and no plan paid
    if plan == 'none':
        conn.close()
        msgs = {
            'uz': "🎁 **Sizning 5 ta bepul sinov reklamangiz tugadi.**\n\nDavom etish uchun ta'riflardan birini tanlang va to'lovni amalga oshiring: /premium",
            'ru': "🎁 **Ваши 5 бесплатные пробные рекламы закончились.**\n\nВыберите тариф и оплатите продолжение: /premium",
            'en': "🎁 **Your 5 free trial ads are over.**\n\nChoose a plan and pay to continue: /premium"
        }
        return False, msgs.get(lang, msgs['uz'])

    # 4. Success Reset daily
    if last_reset != today:
        cursor.execute("UPDATE users SET daily_count = 0, last_reset = ? WHERE user_id = ?", (today, user_id))
        count = 0
        
    limit = 3 if plan == 'basic' else (20 if plan == 'standard' else float('inf'))
    
    if count >= limit:
        conn.close()
        msgs = {
            'uz': f"⚠️ **Bugungi limit tugadi ({limit}/{limit})**\n\nErtaga yangilanadi yoki ta'rifni o'zgartiring: /premium",
            'ru': f"⚠️ **Дневной лимит исчерпан ({limit}/{limit})**\n\nОбновится завтра или смените тариф: /premium",
            'en': f"⚠️ **Daily limit reached ({limit}/{limit})**\n\nResets tomorrow or change plan: /premium"
        }
        return False, msgs.get(lang, msgs['uz'])
    
    cursor.execute("UPDATE users SET daily_count = daily_count + 1, total_history = total_history + 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True, ""

def get_stats():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM users WHERE plan != 'none'")
    premium = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM users WHERE status = 'banned'")
    banned = cursor.fetchone()[0]
    conn.close()
    return total, premium, banned

def get_all_users():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, phone, plan, status FROM users")
    users = cursor.fetchall()
    conn.close()
    return users
