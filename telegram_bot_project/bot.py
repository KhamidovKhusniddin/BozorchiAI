import telebot
from telebot import types
import logging
import io
import time
from config import BOT_TOKEN
from gemini_service import analyze_product_image
from cerebras_service import generate_marketing_text
from database import init_db, get_user, save_user, increment_and_check_limit, update_subscription, get_all_users, get_stats, set_pending_plan, get_admins, set_admin
from image_utils import add_watermark
from datetime import datetime, timedelta

# Logging
logging.basicConfig(level=logging.INFO)

# Database
init_db()

# Bot
bot = telebot.TeleBot(BOT_TOKEN)

# Temp storage
user_temp_data = {}

# --- TRANSLATIONS ---
STRINGS = {
    'uz': {
        'welcome': "👋 **Xush kelibsiz!**\n\nMen **Bozorchi AI** — mahsulotlaringizni sotuvchi matnlarga aylantiruvchi yordamchingizman.\n\n🚀 **Imkoniyatlar:**\n• Rasmdagi mahsulotni tanish\n• Professional matn yaratish\n• 5 ta bepul sinov reklamasi",
        'reg_btn': "📞 Raqamni ulash",
        'main_ad': "📸 Reklama yaratish",
        'main_profile': "👤 Profilim",
        'main_premium': "💎 Premium",
        'main_help': "ℹ️ Yordam",
        'main_lang': "🌐 Tilni o'zgartirish",
        'main_channel': "📢 Kanal/Guruh ulash",
        'ask_photo': "🖼 Iltimos, mahsulot **rasmini** yuboring.",
        'ask_info': "✍️ Mahsulot **nomi va narxini** yozing:",
        'analyzing': "⚙️ **Ishlov berish boshlandi...**",
        'step_1': "📥 Rasm yuklanmoqda...",
        'step_2': "👁 Gemini tahlil qilmoqda...",
        'step_3': "⚡ Cerebras matn tuzmoqda...",
        'done': "✅ Tayyor!",
        'help_text': "📖 **Yordam bo'limi**\n\n1. `Reklama yaratish` tugmasini bosing.\n2. Rasm yuboring.\n3. Dastlabki 5 ta reklama **BEPUL**.\n4. Keyin ta'rif tanlashingiz kerak.\n\n🆘 Savollar: [Admin](https://t.me/khusniddinkhamidov)",
        'premium_text': f"✨ **Bozorchi AI - Ta'riflar**\n\n🎁 **Trial:** Birinchi 5 ta reklama bepul!\n\n1️⃣ **BASIC**\n└ Kuniga 3 ta reklama | 5,000 so'm/kun\n\n2️⃣ **STANDARD**\n└ Kuniga 20 ta reklama | $5/hafta\n\n3️⃣ **BUSINESS**\n└ Cheksiz reklamalar | $18/oy\n\n💳 **TO'LOV QILISH:**\nTo'lov rekvizitlarini olish uchun **Admin**ga yozing:\n👤 [Admin bilan bog'lanish](https://t.me/khusniddinkhamidov)\n\nTo'lov qilgach, **chek rasmini** shu yerga yuboring.",
        'channel_setup': "📢 **Kanal yoki Guruhni ulash**\n\n🔹 **Kanal uchun:** Botni admin qiling va kanaldan biror xabarni shu yerga **Forward** qiling.\n\n🔹 **Guruh uchun:** Botni guruhga qo'shing, admin qiling va guruh ichida `/connect` deb yozing.",
        'channel_connected': "✅ Muvaffaqiyatli ulandi: ",
        'channel_error': "❌ Xatolik! Bot admin ekanligini tekshiring va qayta urinib ko'ring.",
        'ask_receipt': "📸 Iltimos, to'lov cheki (skrinshot) rasmini yuboring:",
        'receipt_sent': "✅ Chek qabul qilindi! Admin ko'rib chiqqandan so'ng (10-15 min) ta'rifingiz yoqiladi.",
        'ask_tone': "🎨 Matn qaysi uslubda yozilsin?",
        'tone_formal': "👔 Rasmiy",
        'tone_fun': "😊 Do'stona",
        'tone_sales': "🔥 Sotuvchi (Agressiv)",
    },
    'ru': {
        'welcome': "👋 **Добро пожаловать!**\n\nЯ **Bozorchi AI** — ваш помощник.\n\n🚀 **Возможности:**\n• AI распознавание фото\n• Профессиональный текст\n• 5 бесплатных проб",
        'reg_btn': "📞 Отправить номер",
        'main_ad': "📸 Создать рекламу",
        'main_profile': "👤 Профиль",
        'main_premium': "💎 Премиум",
        'main_help': "ℹ️ Помощь",
        'main_lang': "🌐 Изменить язык",
        'main_channel': "📢 Подключить канал",
        'ask_photo': "🖼 Пожалуйста, отправьте **фото** товара.",
        'ask_info': "✍️ Напишите **название и цену**:",
        'analyzing': "⚙️ **Обработка...**",
        'step_1': "📥 Загрузка...",
        'step_2': "👁 Gemini анализ...",
        'step_3': "⚡ Cerebras пишет...",
        'done': "✅ Готово!",
        'help_text': "📖 **Помощь**\n\n1. Нажмите `Создать рекламу`.\n2. Первые 5 реклам **БЕСПЛАТНО**.\n3. Далее требуется подписка.\n\n🆘 Контакт: [Admin](https://t.me/khusniddinkhamidov)",
        'premium_text': f"✨ **Bozorchi AI - Тарифы**\n\n🎁 **Проба:** Первые 5 бесплатно!\n\n1️⃣ **BASIC**\n└ 3 в день | 5,000 сум/день\n\n2️⃣ **STANDARD**\n└ 20 в день | $5/неделя\n\n3️⃣ **BUSINESS**\n└ Безлимит | $18/месяц\n\n💳 **ОПЛАТА:**\nНапишите **Админу**, чтобы получить реквизиты:\n👤 [Написать Админу](https://t.me/khusniddinkhamidov)\n\nПосле оплаты отправьте **фото чека** сюда.",
        'channel_setup': "📢 **Подключение канала**\n\n1. Добавьте бота в **Админы** вашего канала.\n2. Перешлите (**Forward**) любое сообщение из канала сюда или напишите username (например: @mychannel).",
        'channel_connected': "✅ Канал успешно подключен: ",
        'channel_error': "❌ Ошибка! Убедитесь, что бот является админом, и попробуйте снова.",
        'ask_receipt': "📸 Пожалуйста, отправьте фото чека (скриншот):",
        'receipt_sent': "✅ Чек принят! Тариф будет активирован после проверки админом (10-15 мин).",
        'ask_tone': "🎨 В каком стиле написать текст?",
        'tone_formal': "👔 Официальный",
        'tone_fun': "😊 Дружелюбный",
        'tone_sales': "🔥 Продающий (Агрессивный)",
    },
    'en': {
        'welcome': "👋 **Welcome!**\n\nI am **Bozorchi AI**.\n\n🚀 **Features:**\n• AI product recognition\n• Marketing copywriting\n• 5 free trial ads",
        'reg_btn': "📞 Share contact",
        'main_ad': "📸 Create Ad",
        'main_profile': "👤 Profile",
        'main_premium': "💎 Premium",
        'main_help': "ℹ️ Help",
        'main_lang': "🌐 Change Language",
        'main_channel': "📢 Connect Channel",
        'ask_photo': "🖼 Please send a **photo**.",
        'ask_info': "✍️ Write **name and price**:",
        'analyzing': "⚙️ **Processing...**",
        'step_1': "📥 Downloading...",
        'step_2': "👁 Gemini analysis...",
        'step_3': "⚡ Cerebras writing...",
        'done': "✅ Done!",
        'help_text': "📖 **Help Section**\n\n1. Click `Create Ad`.\n2. First 5 ads are **FREE**.\n3. Then upgrade required.\n\n🆘 Support: [Admin](https://t.me/khusniddinkhamidov)",
        'premium_text': f"✨ **Bozorchi AI - Plans**\n\n🎁 **Trial:** First 5 ads free!\n\n1️⃣ **BASIC**\n└ 3 ads/day | 5,000 UZS/day\n\n2️⃣ **STANDARD**\n└ 20 ads/day | $5/week\n\n3️⃣ **BUSINESS**\n└ Unlimited ads | $18/month\n\n💳 **PAYMENT:**\nContact **Admin** for payment details:\n👤 [Contact Admin](https://t.me/khusniddinkhamidov)\n\nAfter payment, send the **receipt photo** here.",
        'channel_setup': "📢 **Connect Channel**\n\n1. Add bot as **Admin** to your channel.\n2. **Forward** a message from channel here or send username (e.g., @mychannel).",
        'channel_connected': "✅ Channel connected successfully: ",
        'channel_error': "❌ Error! Make sure bot is Admin in the channel and try again.",
        'ask_receipt': "📸 Please send the receipt photo (screenshot):",
        'receipt_sent': "✅ Receipt received! Plan will be active after admin review (10-15 min).",
        'ask_tone': "🎨 Which tone should be used?",
        'tone_formal': "👔 Formal",
        'tone_fun': "😊 Friendly",
        'tone_sales': "🔥 Sales (Aggressive)",
    }
}

# --- UI COMPONENTS ---

def get_lang_keyboard():
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("🇺🇿 O'zbek", callback_data="setlang_uz"),
        types.InlineKeyboardButton("🇷🇺 Русский", callback_data="setlang_ru"),
        types.InlineKeyboardButton("🇺🇸 English", callback_data="setlang_en")
    )
    return markup

def get_main_keyboard(lang):
    s = STRINGS.get(lang, STRINGS['uz'])
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(s['main_ad'])
    markup.row(s['main_profile'], s['main_premium'])
    markup.row(s['main_help'], s['main_lang'])
    markup.row(s['main_channel'])
    return markup

def get_reg_keyboard(lang):
    s = STRINGS.get(lang, STRINGS['uz'])
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(types.KeyboardButton(s['reg_btn'], request_contact=True))
    return markup


# --- HANDLERS ---

@bot.message_handler(commands=['start'])
def start_command(message):
    bot.send_message(message.chat.id, "🌐 Tilni tanlang / Выберите язык / Select language:", reply_markup=get_lang_keyboard())

@bot.callback_query_handler(func=lambda call: call.data.startswith('setlang_'))
def set_language(call):
    lang = call.data.split('_')[1]
    save_user(call.message.chat.id, lang=lang)
    user = get_user(call.message.chat.id)
    
    s = STRINGS[lang]
    if not user or not user[1]: # No phone
        bot.edit_message_text(s['welcome'], call.message.chat.id, call.message.message_id, parse_mode="Markdown")
        bot.send_message(call.message.chat.id, "🤖 👇", reply_markup=get_reg_keyboard(lang))
    else:
        bot.edit_message_text(s['welcome'], call.message.chat.id, call.message.message_id, parse_mode="Markdown")
        bot.send_message(call.message.chat.id, "✅", reply_markup=get_main_keyboard(lang))

@bot.message_handler(func=lambda m: m.text in [STRINGS['uz']['main_profile'], STRINGS['ru']['main_profile'], STRINGS['en']['main_profile']])
def profile_view(message):
    user = get_user(message.chat.id)
    lang = user[8] or 'uz'
    
    plan_name = user[4].upper()
    if plan_name == 'NONE':
        plan_name = "TRIAL (FREE)" if lang == 'uz' else "TRIAL"
        
    plan_emoji = "" if user[4] == 'none' else ("🥉" if user[4] == 'basic' else ("🥈" if user[4] == 'standard' else "🥇"))
    expiry = user[7] if user[7] else "Muddatsiz"
    
    profile_text = (
        f"👤 **{STRINGS[lang]['main_profile']}**\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"📞 **Tel:** `{user[1]}`\n"
        f"💎 **Plan:** {plan_emoji} {plan_name}\n"
        f"📅 **Expiry:** {expiry}\n"
        f"📊 **Usage:** {user[5]} ads today\n"
        f"📈 **Total Created:** {user[10]}\n"
        f"🌐 **Lang:** {lang.upper()}\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )
    bot.send_message(message.chat.id, profile_text, parse_mode="Markdown")

@bot.message_handler(commands=['help'])
@bot.message_handler(func=lambda m: m.text in [STRINGS['uz']['main_help'], STRINGS['ru']['main_help'], STRINGS['en']['main_help']])
def help_view(message):
    user = get_user(message.chat.id)
    lang = user[8] if user and user[8] else 'uz'
    bot.send_message(message.chat.id, STRINGS[lang]['help_text'], parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text in [STRINGS['uz']['main_lang'], STRINGS['ru']['main_lang'], STRINGS['en']['main_lang']])
def change_lang_view(message):
    start_command(message)

@bot.message_handler(commands=['connect'])
def group_connect_command(message):
    if message.chat.type not in ['group', 'supergroup']:
        bot.reply_to(message, "⚠️ Bu buyruq faqat guruhlar ichida ishlaydi.")
        return

    # Check if user is admin (simple check, or trust the user since they have to trigger it)
    # Better to check if the sender is the one who initiated the action, or just bind it to the sender.
    user_id = message.from_user.id
    chat_id = message.chat.id
    
    try:
        # Check if bot is admin
        bot.get_chat_member(chat_id, bot.get_me().id) 
        
        save_user(user_id, connected_channel=chat_id)
        bot.reply_to(message, f"✅ **Guruh muvaffaqiyatli ulandi!**\nID: `{chat_id}`\n\nEndi botdagi reklama yaratish menyusidan reklamalarni to'g'ridan-to'g'ri shu guruhga yuborishingiz mumkin.", parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"❌ Xatolik! Bot guruhda admin ekanligini tekshiring.\nError: {e}")

@bot.message_handler(func=lambda m: m.text in [STRINGS['uz']['main_channel'], STRINGS['ru']['main_channel'], STRINGS['en']['main_channel']])
def channel_setup_view(message):
    user = get_user(message.chat.id)
    lang = user[8] or 'uz'
    user_temp_data[message.chat.id] = {'is_setting_channel': True}
    bot.send_message(message.chat.id, STRINGS[lang]['channel_setup'], parse_mode="Markdown")

@bot.message_handler(content_types=['text'], func=lambda m: m.text.startswith('@'))
def channel_setup_text(message):
    chat_id = message.chat.id
    if chat_id in user_temp_data and user_temp_data[chat_id].get('is_setting_channel'):
        user = get_user(chat_id)
        lang = user[8] or 'uz'
        try:
            channel_id = message.text
            bot.get_chat_member(channel_id, bot.get_me().id) # Check admin
            save_user(chat_id, connected_channel=channel_id)
            bot.send_message(chat_id, STRINGS[lang]['channel_connected'] + channel_id)
            del user_temp_data[chat_id]['is_setting_channel']
        except Exception:
            bot.send_message(chat_id, STRINGS[lang]['channel_error'])


@bot.message_handler(commands=['premium'])
@bot.message_handler(func=lambda m: m.text in [STRINGS['uz']['main_premium'], STRINGS['ru']['main_premium'], STRINGS['en']['main_premium']])
def premium_view(message):
    user = get_user(message.chat.id)
    lang = user[8] if user and user[8] else 'uz'
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🥉 BASIC", callback_data="buy_plan_basic"),
        types.InlineKeyboardButton("🥈 STANDARD", callback_data="buy_plan_standard"),
        types.InlineKeyboardButton("🥇 BUSINESS", callback_data="buy_plan_business")
    )
    bot.send_message(message.chat.id, STRINGS[lang]['premium_text'], reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data.startswith('buy_plan_'))
def handle_buy_plan(call):
    plan = call.data.split('_')[2]
    user = get_user(call.message.chat.id)
    lang = user[8] or 'uz'
    set_pending_plan(call.message.chat.id, plan)
    bot.edit_message_text(STRINGS[lang]['ask_receipt'], call.message.chat.id, call.message.message_id, parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text in [STRINGS['uz']['main_ad'], STRINGS['ru']['main_ad'], STRINGS['en']['main_ad']])
def ad_start(message):
    user = get_user(message.chat.id)
    lang = user[8] or 'uz'
    bot.send_message(message.chat.id, STRINGS[lang]['ask_photo'], parse_mode="Markdown")

@bot.message_handler(content_types=['contact'])
def handle_contact(message):
    save_user(message.chat.id, phone=message.contact.phone_number)
    user = get_user(message.chat.id)
    lang = user[8] or 'uz'
    bot.send_message(message.chat.id, "✅ Done! Send your Telegram link:", reply_markup=types.ReplyKeyboardRemove())
    bot.register_next_step_handler(message, set_tg_link)

def set_tg_link(message):
    save_user(message.chat.id, telegram_link=message.text)
    bot.send_message(message.chat.id, "Instagram link (or 'no'):")
    bot.register_next_step_handler(message, set_insta_link)

def set_insta_link(message):
    user = get_user(message.chat.id)
    lang = user[8] or 'uz'
    if message.text.lower() != 'no': save_user(message.chat.id, instagram_link=message.text)
    bot.send_message(message.chat.id, "🎉 Setup complete!", reply_markup=get_main_keyboard(lang))

@bot.message_handler(content_types=['photo'])
def handle_all_photos(message):
    chat_id = message.chat.id
    user = get_user(chat_id)
    if not user or not user[1]: return start_command(message)
    
    # Check if user is setting up a channel
    if chat_id in user_temp_data and user_temp_data[chat_id].get('is_setting_channel'):
        # Handle Forwarded Channel Message
        if message.forward_from_chat:
            try:
                channel_id = message.forward_from_chat.id
                channel_title = message.forward_from_chat.title
                bot.get_chat_member(channel_id, bot.get_me().id) # Check if admin
                save_user(chat_id, connected_channel=channel_id)
                lang = user[8] or 'uz'
                bot.send_message(chat_id, STRINGS[lang]['channel_connected'] + channel_title)
                del user_temp_data[chat_id]['is_setting_channel']
            except Exception as e:
                lang = user[8] or 'uz'
                bot.send_message(chat_id, STRINGS[lang]['channel_error'])
            return
    
    # 1. Payment Receipt Check (index 11 is pending_plan)
    if user[11]:
        plan = user[11]
        lang = user[8] or 'uz'
        admins = get_admins()
        
        if not admins:
            bot.send_message(chat_id, "⚠️ Hozirda hech bir admin tizimda qayd etilmagan. Iltimos, `/bozorchi_idea` buyrug'i orqali o'zingizni admin qilib ro'yxatdan o'tkazing.")
            return

        for admin_id in admins:
            markup = types.InlineKeyboardMarkup()
            markup.add(
                types.InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"approve_{chat_id}_{plan}"),
                types.InlineKeyboardButton("❌ Rad etish", callback_data=f"reject_{chat_id}")
            )
            bot.send_photo(admin_id, message.photo[-1].file_id, 
                           caption=f"💰 **Yangi to'lov cheki!**\n\nUser ID: `{chat_id}`\nTel: {user[1]}\nPlan: **{plan.upper()}**", 
                           reply_markup=markup, parse_mode="Markdown")
        
        bot.send_message(chat_id, STRINGS[lang]['receipt_sent'], parse_mode="Markdown")
        return

    # 2. Standard Ad Creation (Limit check)
    allowed, error_msg = increment_and_check_limit(chat_id)
    if not allowed:
        bot.send_message(chat_id, error_msg, parse_mode="Markdown")
        return
        
    lang = user[8] or 'uz'
    user_temp_data[chat_id] = {'photo_id': message.photo[-1].file_id}
    bot.send_message(chat_id, STRINGS[lang]['ask_info'], parse_mode="Markdown")
    bot.register_next_step_handler(message, process_info)

@bot.callback_query_handler(func=lambda call: call.data.startswith('approve_') or call.data.startswith('reject_'))
def handle_admin_payment_decision(call):
    admins = get_admins()
    if call.message.chat.id not in admins: return
    parts = call.data.split('_')
    action = parts[0]
    u_id = parts[1]
    
    if action == "approve":
        plan = parts[2]
        days = 1 if plan == 'basic' else (7 if plan == 'standard' else 30)
        expiry = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
        update_subscription(int(u_id), plan, expiry)
        bot.send_message(int(u_id), f"✅ **Tabriklaymiz!**\nTo'lovingiz tasdiqlandi. **{plan.upper()}** ta'rifi faollashtirildi.", parse_mode="Markdown")
        bot.edit_message_caption(caption=call.message.caption + "\n\n✅ TA'RIF YOQILDI.", chat_id=call.message.chat.id, message_id=call.message.message_id)
    else:
        bot.send_message(int(u_id), "❌ **Kechirasiz!**\nTo'lovingiz rad etildi. Iltimos, qaytadan yuboring yoki admin bilan bog'laning.", parse_mode="Markdown")
        set_pending_plan(int(u_id), None) # Clear it so they can try again
        bot.edit_message_caption(caption=call.message.caption + "\n\n❌ RAD ETILDI.", chat_id=call.message.chat.id, message_id=call.message.message_id)

def process_info(message):
    chat_id = message.chat.id
    if chat_id not in user_temp_data: return
    
    # Save product info
    user_temp_data[chat_id]['product_text'] = message.text
    
    user = get_user(chat_id)
    lang = user[8] or 'uz'
    s = STRINGS[lang]
    
    # Ask Tone
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton(s['tone_sales'], callback_data="tone_Sales"),
        types.InlineKeyboardButton(s['tone_formal'], callback_data="tone_Formal"),
        types.InlineKeyboardButton(s['tone_fun'], callback_data="tone_Friendly") # Mapped Fun -> Friendly for prompt
    )
    bot.send_message(chat_id, s['ask_tone'], reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data.startswith('tone_'))
def handle_tone_selection(call):
    chat_id = call.message.chat.id
    if chat_id not in user_temp_data: 
        bot.delete_message(chat_id, call.message.message_id) # Cleanup old button
        return
        
    tone = call.data.split('_')[1]
    bot.delete_message(chat_id, call.message.message_id) # Remove buttons
    
    user = get_user(chat_id)
    lang = user[8] or 'uz'
    s = STRINGS[lang]
    
    user_links = f"Telefon: {user[1]}"
    if user[2]: user_links += f", Telegram: {user[2]}"
    if user[3]: user_links += f", Instagram: {user[3]}"
    
    waiting_msg = bot.send_message(chat_id, s['analyzing'] + "\n`[░░░░░░░░░░] 0%`", parse_mode="Markdown")
    
    try:
        # Steps with bar
        bot.edit_message_text(f"📥 {s['step_1']}\n`[██░░░░░░░░] 20%`", chat_id, waiting_msg.message_id, parse_mode="Markdown")
        file_info = bot.get_file(user_temp_data[chat_id]['photo_id'])
        img = bot.download_file(file_info.file_path)
        
        bot.edit_message_text(f"👁 {s['step_2']}\n`[█████░░░░░] 50%`", chat_id, waiting_msg.message_id, parse_mode="Markdown")
        analysis = analyze_product_image(img)
        
        bot.edit_message_text(f"⚡ {s['step_3']}\n`[████████░░] 85%`", chat_id, waiting_msg.message_id, parse_mode="Markdown")
        # Pass the tone here
        marketing = generate_marketing_text(analysis, user_temp_data[chat_id]['product_text'], user_links, lang=lang, tone=tone)
        
        bot.edit_message_text(f"{s['done']}\n`[██████████] 100%`", chat_id, waiting_msg.message_id, parse_mode="Markdown")
        
        if marketing:
            try:
                if user[4] == 'none':
                    # Trial/Free user -> Add Watermark
                    final_img = add_watermark(img)
                    bot.send_photo(chat_id, final_img, caption=marketing, parse_mode="Markdown")
                else:
                    # Premium user -> No Watermark
                    sent_msg = bot.send_photo(chat_id, user_temp_data[chat_id]['photo_id'], caption=marketing, parse_mode="Markdown")
            except Exception as e:
                # Fallback if Markdown fails
                if "parse entities" in str(e) or "can't parse entities" in str(e):
                    if user[4] == 'none':
                        bot.send_photo(chat_id, final_img, caption=marketing)
                    else:
                        bot.send_photo(chat_id, user_temp_data[chat_id]['photo_id'], caption=marketing)
                else:
                    raise e
            
            # Save data for posting
            if 'final_ad_data' not in user_temp_data[chat_id]: user_temp_data[chat_id]['final_ad_data'] = {}
            user_temp_data[chat_id]['final_ad_data'] = {
                'photo': img if user[4] == 'none' else user_temp_data[chat_id]['photo_id'],
                'caption': marketing,
                'is_file_id': (user[4] != 'none')
            }

            # Channel Post Button
            chan_markup = types.InlineKeyboardMarkup()
            chan_markup.add(types.InlineKeyboardButton("📤 Kanalga joylash / Post to Channel", callback_data="post_channel"))
            bot.send_message(chat_id, "📢 **Kanalga joylash**\n\nAgar natija ma'qul bo'lsa, uni to'g'ridan-to'g'ri kanalingizga chiqarishingiz mumkin:", reply_markup=chan_markup, parse_mode="Markdown")

    except Exception as e:
        bot.send_message(chat_id, f"Error: {e}")
    finally:
        time.sleep(1)
        bot.delete_message(chat_id, waiting_msg.message_id)
        if chat_id in user_temp_data: del user_temp_data[chat_id]

@bot.callback_query_handler(func=lambda call: call.data == "post_channel")
def post_to_channel(call):
    chat_id = call.message.chat.id
    user = get_user(chat_id)
    lang = user[8] or 'uz'
    
    if user[13]: # connected_channel (index 13)
        try:
            channel_id = user[13]
            data = user_temp_data.get(chat_id, {}).get('final_ad_data')
            if not data:
                bot.answer_callback_query(call.id, "Eski ma'lumot topilmadi.", show_alert=True)
                return

            if data['is_file_id']:
                try:
                    bot.send_photo(channel_id, data['photo'], caption=data['caption'], parse_mode="Markdown")
                except Exception as e:
                     if "parse entities" in str(e):
                         bot.send_photo(channel_id, data['photo'], caption=data['caption'])
                     else: raise e
            else:
                try:
                    bot.send_photo(channel_id, data['photo'], caption=data['caption'], parse_mode="Markdown")
                except Exception as e:
                     if "parse entities" in str(e):
                         bot.send_photo(channel_id, data['photo'], caption=data['caption'])
                     else: raise e
            
            bot.answer_callback_query(call.id, "✅ Kanalga yuborildi!", show_alert=True)
            bot.delete_message(chat_id, call.message.message_id)
        except Exception as e:
            bot.answer_callback_query(call.id, f"Xatolik: {e}", show_alert=True)
    else:
        bot.answer_callback_query(call.id, "Kanal ulanmagan! Asosiy menyudan 'Kanalni ulash' tugmasini bosing.", show_alert=True)

# --- ADMIN PANEL ---
ADMIN_PASSWORD = "admin777"

@bot.message_handler(commands=['bozorchi_idea'])
def admin_auth(message):
    user_id = message.chat.id
    admins = get_admins()
    if user_id in admins:
        show_admin_menu(user_id)
    else:
        msg = bot.send_message(user_id, "🔐 **Admin panel uchun parolni kiriting:**", parse_mode="Markdown")
        bot.register_next_step_handler(msg, check_admin_password)

def check_admin_password(message):
    user_id = message.chat.id
    if message.text == ADMIN_PASSWORD:
        set_admin(user_id, 1)
        bot.send_message(user_id, "✅ **Muvaffaqiyatli kirildi!**\nSiz endi doimiy adminsiz.", parse_mode="Markdown")
        show_admin_menu(user_id)
    else:
        bot.send_message(user_id, "❌ **Xato parol!**")

def show_admin_menu(user_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📢 Xabar yuborish", callback_data="admin_broadcast"),
        types.InlineKeyboardButton("📊 To'liq Statistika", callback_data="admin_stats"),
        types.InlineKeyboardButton("👥 Foydalanuvchilar", callback_data="admin_users"),
        types.InlineKeyboardButton("🔑 Parolni o'zgartirish", callback_data="admin_changepass")
    )
    bot.send_message(user_id, "👨‍💻 **Bozorchi AI - Admin Boshqaruvi**\n\nQuyidagi vositalardan foydalaning:", reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data.startswith('admin_'))
def handle_admin_cb(call):
    user_id = call.message.chat.id
    admins = get_admins()
    if user_id not in admins:
        bot.answer_callback_query(call.id, "Siz admin emassiz!", show_alert=True)
        return
        
    action = call.data.split('_')[1]
    
    if action == "stats":
        total, premium, banned = get_stats()
        text = (
            "📊 **Bot Statistikasi**\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"👥 Jami foydalanuvchilar: `{total}`\n"
            f"💎 Premium foydalanuvchilar: `{premium}`\n"
            f"🚫 Bloklanganlar: `{banned}`\n"
            "━━━━━━━━━━━━━━━━━━━━"
        )
        bot.send_message(user_id, text, parse_mode="Markdown")
    
    elif action == "broadcast":
        bot.send_message(user_id, "📢 **Barcha foydalanuvchilarga xabar yuborish.**\n\nMatnni kiriting:", parse_mode="Markdown")
        bot.register_next_step_handler(call.message, do_broadcast)

    elif action == "users":
        users = get_all_users()
        text = "👥 **Foydalanuvchilar ro'yxati:**\n\n"
        for u in users[:20]:
            role = "🚫" if u[3] == 'banned' else ("💎" if u[2] != 'free' else "👤")
            text += f"{role} ID: `{u[0]}` | {u[1]} | {u[2].upper()}\n"
        bot.send_message(user_id, text, parse_mode="Markdown")

    elif action == "changepass":
        bot.send_message(user_id, "🔑 **Yangi admin parolini kiriting:**", parse_mode="Markdown")
        bot.register_next_step_handler(call.message, do_change_pass)

def do_change_pass(message):
    admins = get_admins()
    if message.chat.id not in admins: return
    global ADMIN_PASSWORD
    new_pass = message.text.strip()
    if len(new_pass) < 4:
        bot.send_message(message.chat.id, "❌ Parol juda qisqa (kamida 4 ta belgi)!")
    else:
        ADMIN_PASSWORD = new_pass
        bot.send_message(message.chat.id, f"✅ Admin paroli muvaffaqiyatli o'zgartirildi: `{new_pass}`", parse_mode="Markdown")

def do_broadcast(message):
    admins = get_admins()
    if message.chat.id not in admins: return
    users_data = get_all_users()
    total_users = [u[0] for u in users_data]
    count = 0
    waiting = bot.send_message(message.chat.id, "⏳ Xabar yuborilmoqda...")
    
    for u_id in total_users:
        try:
            bot.send_message(u_id, message.text)
            count += 1
        except: pass
    
    bot.edit_message_text(f"✅ {count} ta foydalanuvchiga xabar muvaffaqiyatli yuborildi.", message.chat.id, waiting.message_id)


if __name__ == "__main__":
    print("Bozorchi AI (Multi-lang + Admin) running...")
    bot.infinity_polling()
