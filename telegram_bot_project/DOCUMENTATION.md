# 🤖 Bozorchi AI - Tizim Hujjati

🚀 **Bozorchi AI** — bu mahsulotlar rasmini tahlil qilib, ular uchun professional va sotuvchi reklama matnlarini yaratib beruvchi aqlli Telegram bot.

---

## 🛠 1. Texnik Stack (Texnologiyalar)

*   **Google Gemini (Flash-latest):** Rasmlarni tahlil qilish (mahuslot turi, rangi, materiali, dizayni) uchun.
*   **Cerebras Systems (Llama-3.3-70B):** Yuqori tezlikda professional marketing matnlarini tuzish uchun.
*   **SQLite:** Foydalanuvchi ma'lumotlari, obunalar va statistikalar uchun.
*   **pyTelegramBotAPI (Telebot):** Bot interfeysi va foydalanuvchi bilan muloqot uchun.
*   **Pillow (PIL):** Rasmga suv belgisi (watermark) qo'shish uchun.

---

## 🚀 2. Foydalanuvchi Yo'li (User Flow)

1.  **Til tanlash:** Botga kirganda `UZ`, `RU`, `EN` tillaridan biri tanlanadi.
    *   Asosiy menyuda "🌐 Tilni o'zgartirish" tugmasi orqali istalgan vaqtda tilni o'zgartirish mumkin.
2.  **Ro'yxatdan o'tish:** Reklama matnida aloqa ma'lumotlari chiqishi uchun foydalanuvchi:
    *   Telefon raqamini yuboradi.
    *   Telegram havolasini (link) yozadi.
    *   Instagram havolasini yozadi (ixtiyoriy).
3.  **Trial (Sinov) davri:** Har bir yangi foydalanuvchiga **5 ta bepul** reklama yaratish imkoniyati beriladi.
    *   *Eslatma:* Trial rejimida rasmlarga "Created by Bozorchi AI" suvi belgisi qo'shiladi.
4.  **Reklama yaratish:** 
    *   Mahsulot rasmi yuboriladi.
    *   Mahsulot nomi va narxi yoziladi.
    *   **Ohang (Tone) tanlanadi:**
        *   👔 Rasmiy (Formal)
        *   😊 Do'stona (Friendly)
        *   🔥 Sotuvchi (Aggressive Sales)
    *   AI rasm va matnni birlashtirib, tanlangan uslubda reklama matnini chiqarib beradi.

---

## 💎 3. Monetizatsiya va To'lov Tizimi

Botda 3 xil pullik ta'rif mavjud:

| Ta'rif | Imkoniyat | Narxi | Muddat |
| :--- | :--- | :--- | :--- |
| **🥉 BASIC** | Kuniga 3 ta reklama | 5,000 so'm | 1 Kun |
| **🥈 STANDARD** | Kuniga 20 ta reklama | $5 ≈ 65,000 so'm | 1 hafta (7 kun) |
| **🥇 BUSINESS** | Cheksiz reklamalar | $18 ≈ 230,000 so'm | 1 oy (30 kun) |

### 💳 To'lov jarayoni (Manual P2P):
1.  Foydalanuvchi `/premium` bo'limidan plan tanlaydi.
2.  Bot foydalanuvchiga **Admin** bilan bog'lanish havolasini beradi.
3.  Foydalanuvchi Admindan rekvizit olib, to'lov qilgach, **chek rasmini** botga yuboradi.
4.  Chek avtomatik ravishda **Admin Panel**ga tasdiqlash uchun yuboriladi.
5.  Admin:
    *   ✅ **Tasdiqlash:** Obuna avtomatik faollashadi.
    *   ❌ **Rad etish:** Foydalanuvchiga xabar boradi.

---

## 👨‍💻 4. Admin Panel (Boshqaruv)

*   **Yashirin buyruq:** `/bozorchi_idea`
*   **Parol:** `admin777`
*   **Doimiy admin:** Bir marta kirgan admin bazaga saqlanadi va bot o'chib yonsa ham admin bo'lib qoladi.

### Admin imkoniyatlari:
*   **To'lovlarnit boshqarish:** Cheklarni ko'rish va tasdiqlash/rad etish.
*   **Statistika:** Foydalanuvchilar soni, premium a'zolar.
*   **Broadcast:** Barcha foydalanuvchilarga xabar yuborish.

---

## 📂 5. Fayl Strukturasi

*   `bot.py`: Asosiy bot kodi.
*   `gemini_service.py`: Rasm tahlili logikasi.
*   `cerebras_service.py`: Matn generatsiya logikasi.
*   `image_utils.py`: Suv belgisi qo'shish funksiyasi.
*   `database.py`: Bazaga oid barcha funksiyalar.
*   `config.py`: Konfiguratsiya fayli.
*   `.env`: Maxfiy kalitlar (API Keys, Payment Info).

---

## ✅ 6. Xavfsizlik

1.  **Environment Variables:** Barcha maxfiy kalitlar `.env` faylida.
2.  **Database Persistence:** Adminlar va to'lovlar bazada saqlanadi.
3.  **To'lov Xavfsizligi:** Karta raqami botda ochiq ko'rsatilmaydi, Admin orqali beriladi.
