from openai import OpenAI
from config import CEREBRAS_API_KEY
import logging

client = OpenAI(
    api_key=CEREBRAS_API_KEY,
    base_url="https://api.cerebras.ai/v1",
)

def generate_marketing_text(product_details, user_extra_info, user_links="", lang="uz", tone="Sales"):
    """
    Cerebras Llama-3.3-70b yordamida mahsulot tavsifini chiroyli va sotiladigan holatga keltiradi.
    """
    lang_names = {'uz': "O'zbek", 'ru': "Rus (Russian)", 'en': "Ingliz (English)"}
    target_lang = lang_names.get(lang, "O'zbek")

    prompt = f"""
    Siz eng mohir va tajribali SMM hamda Copywriting ustasisiz. 
    Berilgan mahsulot tahlili va narx ma'lumotlari asosida Telegram uchun estetik jihatdan chiroyli reklama posti yozing.
    
    TILI: Matn QAT'IY {target_lang} tilida bo'lishi kerak.
    OHANG (TONE): {tone} (Shu uslubda yozing)
    
    MA'LUMOTLAR:
    - Mahsulot: {product_details}
    - Narx va izoh: {user_extra_info}
    - Bog'lanish: {user_links}
    
    MATNNING TUZILISHI:
    1. 💎 Sarlavha: Diqqatni tortuvchi, hissiyotga boy qalin sarlavha.
    2. 📜 Tavsif: Mahsulot beradigan foyda haqida 2-3 qatorli abzas.
    3. 🔹 Xususiyatlar: Ma'lumotlarni tartibli ro'yxat qiling.
    4. ━━━━━━━━━━━━━━
       💰 Narxi: {user_extra_info}
       ━━━━━━━━━━━━━━
    
    5. 📞 BOG'LANISH:
       Quyidagi formatda chiroyli qilib yozing (Har biri yangi qatorda bo'lsin):
       📞 [Qo'ng'iroq qilish: +998...](tel:...)
       💬 [Telegramdan yozish](...)
       📸 [Instagram](...) (agar bo'lsa)
    
    MUHIM: Faqat tayyor matnni qaytaring.
    """
    
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b",
            messages=[
                {"role": "system", "content": f"Siz professional marketologsiz. Matnni {target_lang} tilida yozing."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=1000
        )
        return response.choices[0].message.content
    except Exception as e:
        logging.error(f"Cerebras xatoligi: {e}")
        return None
