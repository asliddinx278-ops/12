# 💙 Do'stlik & Tanishuv Bot

O'zbekiston uchun zamonaviy tanishuv va do'stlik bot platformasi.

## 🎯 Yangilangan Funksiyalar

### ✅ Xavfsizlik Yaxshilashlari
- **Environment Variables**: Barcha maxfiy ma'lumotlar `.env` faylida saqlanadi
- **Kuchli Parol**: Admin paroli kamida 16 belgi bo'lishi kerak
- **Git Xavfsizligi**: `.gitignore` orqali maxfiy fayllar himoyalangan

### 🌟 Yangi Funksiyalar

#### 1. **Kundalik Tavsiyalar** ⭐
- Har kuni 3-5 ta maxsus tanlangan profil
- Burj mosligiga qarab filtr
- Telegram bildirnomalari bilan eslatma

#### 2. **Streak Tizimi** 🔥
- Har kunlik faoliyat kuzatuvi
- Badge'lar: 3 kun, 7 kun, 30 kun
- 7 kun streak = 2x limit haftalik

#### 3. **Ice Breaker Savollar** 💬
- Tayyor savollar bilan tanishuv boshla
- Qiyinchilikni bartaraf etish
- 8 ta turli savol

#### 4. **Burj Moslik Foizi** 🌙
- Har bir profilda moslik foizi
- 12 ta burj uchun to'liq database
- Kesh tizimi tez ishlash uchun

#### 5. **Kim Meni Ko'rdi** 👀
- Profilingizni kim ko'rganini bilish
- Premium foydalanuvchilar uchun
- Oxirgi 20 ta ko'rgan odamlar

#### 6. **Profil Boost** 🚀
- 30 daqiqa davomida yuqorida
- Kuniga 1 ta bepul boost
- Referral orqali qo'shimcha

#### 7. **Do'stlik Rejimi** 🤝
- Romantik / Do'stlik / Hamfikrlar
- Maqsadga qarab filtr
- Profilda ko'rsatiladi

### 📊 Kunlik Limitlar

| Funksiya | Limit | Mukofot |
|----------|-------|---------|
| Like | 25 ta | 5 do'st = 1 hafta limitsiz |
| Xabar | 10 ta | 10 do'st = 1 oy limitsiz |
| Super Like | 10 ta | Referral bonuslari |

### 🎁 Guruh Tizimi

- **5 ta do'st** → 1 hafta limitsiz foydalanish
- **10 ta do'st** → 1 oy limitsiz foydalanish
- Guruhga qo'shish avtomatik kuzatiladi

## 🚀 O'rnatish

### 1. Repository ni klonlash
```bash
git clone https://github.com/asliddinx278-ops/12.git
cd 12
```

### 2. Virtual Environment yaratish
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# yoki
venv\Scripts\activate  # Windows
```

### 3. Kutubxonalarni o'rnatish
```bash
pip install -r requirements.txt
```

### 4. Environment Variables sozlash
```bash
cp .env.example .env
# .env faylni tahrirlang va o'z ma'lumotlaringizni kiriting
```

#### .env Fayl Namunasi:
```env
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
DATABASE_URL=postgresql://user:password@localhost:5432/dating_bot
WEBAPP_URL=https://your-webapp-url.com
ADMIN_PASSWORD=YourStrongPassword123!@#

GROUP_CHAT_ID=-1002345678901
GROUP_INVITE_LINK=https://t.me/+your_invite_link
```

### 5. Database ni ishga tushirish
```bash
# PostgreSQL o'rnatilgan bo'lishi kerak
psql -U postgres
CREATE DATABASE dating_bot;
\q
```

### 6. Botni ishga tushirish
```bash
python bot.py
```

## 📦 Texnologiyalar

- **Python 3.10+**
- **aiogram 3.7.0** - Telegram Bot framework
- **PostgreSQL** - Database
- **asyncpg** - Async PostgreSQL driver
- **python-dotenv** - Environment variables
- **HTML/CSS/JavaScript** - Web App

## 🗂️ Loyiha Strukturasi

```
12/
├── bot.py              # Asosiy bot logikasi
├── config.py           # Konfiguratsiya va environment
├── database.py         # Database funksiyalari
├── app.js              # Web App JavaScript
├── index.html          # Web App UI
├── style.css           # Web App styles
├── requirements.txt    # Python kutubxonalari
├── .env.example        # Environment variables namunasi
├── .gitignore          # Git ignore qoidalari
└── README.md           # Bu fayl
```

## 🔒 Xavfsizlik

- **Environment Variables**: Maxfiy ma'lumotlar `.env` da
- **Kuchli Parollar**: 16+ belgi majburiy
- **SQL Injection**: Parametrlashtirilgan so'rovlar
- **Git Ignore**: `.env` va boshqa maxfiy fayllar himoyalangan

## 🐛 Tuzatilgan Kamchiliklar

1. ✅ Maxfiy ma'lumotlar environment variables ga o'tkazildi
2. ✅ Admin paroli mustahkamlandi (16+ belgi)
3. ✅ HTML dan nomaqbul kontentlar (🍺 Pivo, 🍷 Vino) olib tashlandi
4. ✅ Takroriy `<base target="_blank">` taglar tozalandi
5. ✅ Limit nomuvofiqligi tuzatildi (25 like, 10 xabar, 10 super like)
6. ✅ Match notification ikki marta kelmasligini ta'minlash

## 📈 Kelajak Rejalari

- [ ] Voice xabarlar qo'llab-quvvatlash
- [ ] Geolokatsiya (Toshkent, Samarqand va boshqalar)
- [ ] Premium obuna tizimi
- [ ] Advanced analytics
- [ ] Mobile app (React Native)

## 🤝 Hissa qo'shish

Pull requestlar xush kelibsiz! Katta o'zgarishlar uchun avval issue oching.

## 📝 Litsenziya

Bu loyiha shaxsiy foydalanish uchun.

## 📞 Aloqa

Savollar yoki takliflar uchun:
- Telegram: [@asliddinx278](https://t.me/asliddinx278)
- GitHub Issues: [Issues](https://github.com/asliddinx278-ops/12/issues)

---

**Made with ❤️ for Uzbekistan**
