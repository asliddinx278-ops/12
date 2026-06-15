import asyncpg
import json
from datetime import datetime, date, timedelta
from config import DATABASE_URL


async def get_db():
    return await asyncpg.connect(DATABASE_URL)


async def init_db():
    conn = await get_db()
    try:
        # Asosiy users jadvali
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id BIGSERIAL PRIMARY KEY,
                telegram_id BIGINT UNIQUE NOT NULL,
                username TEXT,
                full_name TEXT,
                gender TEXT,
                age INTEGER,
                city TEXT,
                interests TEXT[],
                zodiac TEXT,
                goals TEXT[],
                photo_file_id TEXT,
                photo_base64 TEXT,
                invited_friends INTEGER DEFAULT 0,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS photo_base64 TEXT
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS about TEXT
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS super_likes_used INTEGER DEFAULT 0
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS group_subscribed BOOLEAN DEFAULT FALSE
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS friends_invited INTEGER DEFAULT 0
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS daily_streak INTEGER DEFAULT 0
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS last_active_date DATE
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS relationship_mode TEXT DEFAULT 'romantic'
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS ice_breaker TEXT
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS boost_until TIMESTAMP
        """)

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS premium_until TIMESTAMP
        """)

        # Likes
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS likes (
                id BIGSERIAL PRIMARY KEY,
                from_user BIGINT NOT NULL,
                to_user BIGINT NOT NULL,
                created_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(from_user, to_user)
            )
        """)

        # Matches
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS matches (
                id BIGSERIAL PRIMARY KEY,
                user1 BIGINT NOT NULL,
                user2 BIGINT NOT NULL,
                created_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(user1, user2)
            )
        """)

        # Blocks
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS blocks (
                id BIGSERIAL PRIMARY KEY,
                blocker BIGINT NOT NULL,
                blocked BIGINT NOT NULL,
                created_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(blocker, blocked)
            )
        """)

        # Chat messages
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id BIGSERIAL PRIMARY KEY,
                match_id BIGINT NOT NULL,
                sender_id BIGINT NOT NULL,
                message TEXT NOT NULL,
                is_read BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # ========== YANGI JADVALLAR ==========

        # Kunlik limitlar
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS daily_limits (
                id BIGSERIAL PRIMARY KEY,
                telegram_id BIGINT UNIQUE NOT NULL,
                likes_used INTEGER DEFAULT 0,
                messages_used INTEGER DEFAULT 0,
                super_likes_used INTEGER DEFAULT 0,
                limit_date DATE DEFAULT CURRENT_DATE
            )
        """)

        # Referral rewards - guruhga odam qo'shish orqali bonus
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS referral_rewards (
                id BIGSERIAL PRIMARY KEY,
                telegram_id BIGINT UNIQUE NOT NULL,
                referral_count INTEGER DEFAULT 0,
                unlimited_until TIMESTAMP,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Referral tracking
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS referrals (
                id BIGSERIAL PRIMARY KEY,
                referrer_id BIGINT NOT NULL,
                referred_id BIGINT NOT NULL,
                created_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(referred_id)
            )
        """)

        # Guruhga a'zo bo'lishlarini kuzatish
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS group_members (
                id BIGSERIAL PRIMARY KEY,
                telegram_id BIGINT UNIQUE NOT NULL,
                invited_by BIGINT,
                joined_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Guruhga odam qo'shishlarini kuzatish (referral)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS group_invites (
                id BIGSERIAL PRIMARY KEY,
                inviter_id BIGINT NOT NULL,
                invited_id BIGINT NOT NULL,
                invited_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(inviter_id, invited_id)
            )
        """)

        # ========== YANGI FUNKSIYALAR UCHUN JADVALLAR ==========

        # Kunlik tavsiyalar
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS daily_recommendations (
                id BIGSERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL,
                recommended_user_id BIGINT NOT NULL,
                recommendation_date DATE DEFAULT CURRENT_DATE,
                viewed BOOLEAN DEFAULT FALSE,
                liked BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(user_id, recommended_user_id, recommendation_date)
            )
        """)

        # Profil ko'rishlar tarixi (Kim meni ko'rdi)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS profile_views (
                id BIGSERIAL PRIMARY KEY,
                viewer_id BIGINT NOT NULL,
                viewed_user_id BIGINT NOT NULL,
                viewed_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Profil ko'rishlar tarixi indeksi
        await conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_profile_views_viewed_user 
            ON profile_views(viewed_user_id, viewed_at DESC)
        """)

        # Burj moslik hisoblash natijalarini saqlash (kesh)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS zodiac_compatibility_cache (
                id BIGSERIAL PRIMARY KEY,
                user1_id BIGINT NOT NULL,
                user2_id BIGINT NOT NULL,
                compatibility_score INTEGER NOT NULL,
                calculated_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(user1_id, user2_id)
            )
        """)

        # Streak badge'lar
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS streak_badges (
                id BIGSERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL,
                badge_type TEXT NOT NULL,
                badge_level INTEGER DEFAULT 1,
                earned_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(user_id, badge_type)
            )
        """)

        # Boost tarixi
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS boost_history (
                id BIGSERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL,
                boost_type TEXT DEFAULT 'free',
                boost_duration INTEGER DEFAULT 30,
                activated_at TIMESTAMP DEFAULT NOW(),
                expires_at TIMESTAMP NOT NULL
            )
        """)

    finally:
        await conn.close()


# ========== DAILY LIMITS ==========

async def get_daily_limits(telegram_id):
    """Bugungi kunlik limitlarni olish. Agar yangi kundaligi bo'lsa, reset qiladi."""
    conn = await get_db()
    try:
        # Avval oldingi recordni olish
        row = await conn.fetchrow(
            "SELECT likes_used, messages_used, super_likes_used, limit_date FROM daily_limits WHERE telegram_id = $1",
            telegram_id
        )

        today = date.today()

        if row:
            # Yangi kunmi tekshirish
            if row['limit_date'] < today:
                # Reset kunlik limitlar
                await conn.execute(
                    """UPDATE daily_limits
                       SET likes_used = 0, messages_used = 0, super_likes_used = 0, limit_date = $1
                       WHERE telegram_id = $2""",
                    today, telegram_id
                )
                return {'likes_used': 0, 'messages_used': 0, 'super_likes_used': 0}
            return {
                'likes_used': row['likes_used'],
                'messages_used': row['messages_used'],
                'super_likes_used': row['super_likes_used']
            }
        else:
            # Yangi record yaratish
            await conn.execute(
                "INSERT INTO daily_limits (telegram_id, likes_used, messages_used, super_likes_used, limit_date) VALUES ($1, 0, 0, 0, $2)",
                telegram_id, today
            )
            return {'likes_used': 0, 'messages_used': 0, 'super_likes_used': 0}
    finally:
        await conn.close()


async def is_unlimited(telegram_id):
    """Foydalanuvchi limitsiz davrda ekanligini tekshirish"""
    conn = await get_db()
    try:
        row = await conn.fetchrow(
            "SELECT unlimited_until FROM referral_rewards WHERE telegram_id = $1",
            telegram_id
        )
        if row and row['unlimited_until']:
            return row['unlimited_until'] > datetime.now()
        return False
    finally:
        await conn.close()


async def check_and_increment_limit(telegram_id, limit_type):
    """
    Limitni tekshirish va oshirish.
    limit_type: 'likes', 'messages', 'super_likes'
    Agar limit tugagan bo'lsa False, aks holda True qaytaradi.
    """
    # Avval limitsiz ekanligini tekshirish
    unlimited = await is_unlimited(telegram_id)
    if unlimited:
        return True  # Limitsiz foydalanuvchi - cheklov yo'q

    # Kunlik limitlarni olish
    limits = await get_daily_limits(telegram_id)

    # Default limitlar
    MAX_LIKES = 25
    MAX_MESSAGES = 10
    MAX_SUPER_LIKES = 10

    if limit_type == 'likes':
        if limits['likes_used'] >= MAX_LIKES:
            return False  # Limit tugagan
        await _increment_limit(telegram_id, 'likes_used')
        return True

    elif limit_type == 'messages':
        if limits['messages_used'] >= MAX_MESSAGES:
            return False
        await _increment_limit(telegram_id, 'messages_used')
        return True

    elif limit_type == 'super_likes':
        if limits['super_likes_used'] >= MAX_SUPER_LIKES:
            return False
        await _increment_limit(telegram_id, 'super_likes_used')
        return True

    return False


async def _increment_limit(telegram_id, column):
    """Limit maydonini 1 ga oshirish"""
    conn = await get_db()
    try:
        await conn.execute(
            f"""UPDATE daily_limits
                SET {column} = {column} + 1
                WHERE telegram_id = $1""",
            telegram_id
        )
    finally:
        await conn.close()


async def get_limit_status(telegram_id):
    """Foydalanuvchining to'liq limit statusini olish"""
    unlimited = await is_unlimited(telegram_id)
    if unlimited:
        return {
            'unlimited': True,
            'likes_remaining': 999,
            'messages_remaining': 999,
            'super_likes_remaining': 999
        }

    limits = await get_daily_limits(telegram_id)
    MAX_LIKES = 25
    MAX_MESSAGES = 10
    MAX_SUPER_LIKES = 10

    return {
        'unlimited': False,
        'likes_used': limits['likes_used'],
        'likes_remaining': max(0, MAX_LIKES - limits['likes_used']),
        'messages_used': limits['messages_used'],
        'messages_remaining': max(0, MAX_MESSAGES - limits['messages_used']),
        'super_likes_used': limits['super_likes_used'],
        'super_likes_remaining': max(0, MAX_SUPER_LIKES - limits['super_likes_used'])
    }


# ========== REFERRAL REWARDS ==========

async def process_referral(referrer_id, referred_id):
    """
    Yangi referral qayta ishlash.
    Returns: (success, reward_text)
    """
    conn = await get_db()
    try:
        # Avval referred_id avval referral qilganini tekshirish
        existing = await conn.fetchrow(
            "SELECT id FROM referrals WHERE referred_id = $1", referred_id
        )
        if existing:
            return False, "Bu foydalanuvchi avval referral qilgan."

        # O'zini o'zi qo'shishni oldini olish
        if referrer_id == referred_id:
            return False, "O'zingizni qo'sha olmaysiz."

        # Referralni saqlash
        await conn.execute(
            "INSERT INTO referrals (referrer_id, referred_id) VALUES ($1, $2) ON CONFLICT DO NOTHING",
            referrer_id, referred_id
        )

        # Referral count ni oshirish
        await conn.execute("""
            INSERT INTO referral_rewards (telegram_id, referral_count, updated_at)
            VALUES ($1, 1, NOW())
            ON CONFLICT (telegram_id) DO UPDATE SET
                referral_count = referral_rewards.referral_count + 1,
                updated_at = NOW()
        """, referrer_id)

        # Reward berish
        row = await conn.fetchrow(
            "SELECT referral_count FROM referral_rewards WHERE telegram_id = $1",
            referrer_id
        )
        count = row['referral_count'] if row else 0

        # 5 ta = 1 hafta, 10 ta = 1 oy
        if count == 5:
            until = datetime.now() + timedelta(days=7)
            await conn.execute(
                "UPDATE referral_rewards SET unlimited_until = $1 WHERE telegram_id = $2",
                until, referrer_id
            )
            return True, f"🎉 Tabriklaymiz! {count} ta odam qo'shdingiz. 1 hafta limitsiz foydalanish!"
        elif count == 10:
            until = datetime.now() + timedelta(days=30)
            await conn.execute(
                "UPDATE referral_rewards SET unlimited_until = $1 WHERE telegram_id = $2",
                until, referrer_id
            )
            return True, f"🎉 Ajoyib! {count} ta odam qo'shdingiz. 1 oy limitsiz foydalanish!"

        return True, f"✅ {count} ta odam qo'shildi. 5 tagacha: 1 hafta, 10 tagacha: 1 oy limitsiz."

    finally:
        await conn.close()


async def get_referral_status(telegram_id):
    """Referral statusini olish"""
    conn = await get_db()
    try:
        row = await conn.fetchrow(
            "SELECT referral_count, unlimited_until FROM referral_rewards WHERE telegram_id = $1",
            telegram_id
        )
        if row:
            return {
                'referral_count': row['referral_count'],
                'unlimited_until': row['unlimited_until'].isoformat() if row['unlimited_until'] else None,
                'is_unlimited': row['unlimited_until'] > datetime.now() if row['unlimited_until'] else False
            }
        return {'referral_count': 0, 'unlimited_until': None, 'is_unlimited': False}
    finally:
        await conn.close()


async def get_referral_link(telegram_id, bot_username):
    """Referral link yaratish"""
    return f"https://t.me/{bot_username}?start=ref_{telegram_id}"


async def touch_user_activity(telegram_id):
    """Daily streak va faoliyat tarixini yangilash."""
    conn = await get_db()
    try:
        today = date.today()
        row = await conn.fetchrow(
            "SELECT daily_streak, last_active_date FROM users WHERE telegram_id = $1",
            telegram_id,
        )

        if row:
            streak = int(row['daily_streak'] or 0)
            last_active = row['last_active_date']

            if last_active is None:
                streak = 1
            elif last_active < today:
                streak = streak + 1 if last_active == today - timedelta(days=1) else 1

            await conn.execute(
                "UPDATE users SET daily_streak = $1, last_active_date = $2 WHERE telegram_id = $3",
                streak,
                today,
                telegram_id,
            )
            return {'daily_streak': streak, 'last_active_date': today.isoformat()}

        await conn.execute(
            "INSERT INTO users (telegram_id, daily_streak, last_active_date) VALUES ($1, 1, $2) ON CONFLICT (telegram_id) DO UPDATE SET daily_streak = users.daily_streak + 1, last_active_date = EXCLUDED.last_active_date",
            telegram_id,
            today,
        )
        return {'daily_streak': 1, 'last_active_date': today.isoformat()}
    finally:
        await conn.close()


async def get_user_activity_stats(telegram_id):
    """Foydalanuvchi faoliyat statistikasi."""
    conn = await get_db()
    try:
        row = await conn.fetchrow(
            "SELECT daily_streak, last_active_date, relationship_mode, ice_breaker FROM users WHERE telegram_id = $1",
            telegram_id,
        )
        if row:
            return {
                'daily_streak': int(row['daily_streak'] or 0),
                'last_active_date': row['last_active_date'].isoformat() if row['last_active_date'] else None,
                'relationship_mode': row['relationship_mode'] or 'romantic',
                'ice_breaker': row['ice_breaker'] or 'Qaysi film yoki musiqa sizni eng ko\'proq qiziqtiradi?',
            }
        return {'daily_streak': 0, 'last_active_date': None, 'relationship_mode': 'romantic', 'ice_breaker': 'Qaysi film yoki musiqa sizni eng ko\'proq qiziqtiradi?'}
    finally:
        await conn.close()


async def get_daily_recommendations(telegram_id, limit=5):
    """Bugun uchun tavsiya qilingan profillar."""
    conn = await get_db()
    try:
        rows = await conn.fetch(
            """
            SELECT telegram_id, username, full_name, gender, age, city, about, interests, zodiac, goals, photo_file_id, photo_base64
            FROM users
            WHERE telegram_id != $1 AND is_active = TRUE
            ORDER BY random()
            LIMIT $2
            """,
            telegram_id,
            limit,
        )
        return [dict(row) for row in rows]
    finally:
        await conn.close()


# ========== USER FUNCTIONS ==========

async def save_user(telegram_id, data):
    conn = await get_db()
    try:
        await conn.execute("""
            INSERT INTO users (
                telegram_id, username, full_name, gender, age, city, about, interests,
                zodiac, goals, photo_file_id, photo_base64, relationship_mode, ice_breaker
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14)
            ON CONFLICT (telegram_id) DO UPDATE SET
                username = EXCLUDED.username,
                full_name = EXCLUDED.full_name,
                gender = EXCLUDED.gender,
                age = EXCLUDED.age,
                city = EXCLUDED.city,
                about = EXCLUDED.about,
                interests = EXCLUDED.interests,
                zodiac = EXCLUDED.zodiac,
                goals = EXCLUDED.goals,
                photo_file_id = EXCLUDED.photo_file_id,
                photo_base64 = EXCLUDED.photo_base64,
                relationship_mode = COALESCE(EXCLUDED.relationship_mode, users.relationship_mode),
                ice_breaker = COALESCE(EXCLUDED.ice_breaker, users.ice_breaker),
                is_active = TRUE
        """,
            telegram_id,
            data.get("username"),
            data.get("full_name"),
            data.get("gender"),
            data.get("age"),
            data.get("city"),
            data.get("about"),
            data.get("interests", []),
            data.get("zodiac"),
            data.get("goals", []),
            data.get("photo_file_id"),
            data.get("photo_base64"),
            data.get("relationship_mode") or "romantic",
            data.get("ice_breaker")
        )
        return True
    except Exception as e:
        print(f"Error saving user: {e}")
        return False
    finally:
        await conn.close()


async def get_user(telegram_id):
    conn = await get_db()
    try:
        row = await conn.fetchrow("SELECT * FROM users WHERE telegram_id = $1", telegram_id)
        if row:
            return dict(row)
        return None
    finally:
        await conn.close()


async def search_users(telegram_id, filters):
    conn = await get_db()
    try:
        blocked_ids = await conn.fetch(
            "SELECT blocked FROM blocks WHERE blocker = $1 UNION SELECT blocker FROM blocks WHERE blocked = $1",
            telegram_id
        )
        excluded = [r["blocked"] for r in blocked_ids] + [telegram_id]

        query = """
            SELECT telegram_id, username, full_name, gender, age, city, about, interests, zodiac, goals, photo_file_id, photo_base64
            FROM users
            WHERE telegram_id != ALL($1::bigint[])
            AND is_active = TRUE
        """
        params = [excluded]
        idx = 2

        if filters.get("gender"):
            query += f" AND gender = ${idx}"
            params.append(filters["gender"])
            idx += 1

        if filters.get("age_from"):
            query += f" AND age >= ${idx}"
            params.append(int(filters["age_from"]))
            idx += 1

        if filters.get("age_to"):
            query += f" AND age <= ${idx}"
            params.append(int(filters["age_to"]))
            idx += 1

        if filters.get("city"):
            query += f" AND city ILIKE ${idx}"
            params.append(f"%{filters['city']}%")
            idx += 1

        if filters.get("goals"):
            query += f" AND goals && ${idx}::text[]"
            params.append(filters["goals"])
            idx += 1

        if filters.get("interests"):
            query += f" AND interests && ${idx}::text[]"
            params.append(filters["interests"])
            idx += 1

        # Ism bo'yicha qidirish (yangi)
        if filters.get("name"):
            query += f" AND full_name ILIKE ${idx}"
            params.append(f"%{filters['name']}%")
            idx += 1

        # Burj bo'yicha qidirish (to'g'ridan-to'g'ri)
        if filters.get("zodiac"):
            query += f" AND zodiac ILIKE ${idx}"
            params.append(f"%{filters['zodiac']}%")
            idx += 1

        query += " LIMIT 50"
        rows = await conn.fetch(query, *params)

        # Match va limit status
        match_rows = await conn.fetch(
            "SELECT user1, user2 FROM matches WHERE user1 = $1 OR user2 = $1",
            telegram_id
        )
        match_ids = set()
        for mr in match_rows:
            other = mr['user1'] if mr['user2'] == telegram_id else mr['user2']
            match_ids.add(other)

        result = []
        for row in rows:
            user = dict(row)
            user['can_write'] = user['telegram_id'] in match_ids
            result.append(user)
        return result
    finally:
        await conn.close()


# Har bir burj kaliti uchun barcha mumkin nom variantlari
# Bu ma'lumotlar bazasida turli formatlarda saqlangan burj nomlarini topish uchun
ZODIAC_KEY_TO_NAMES = {
    "qoy": ["Qo'y", "Qo'y (Aries)", "Aries", "♈", "qoy", "qo'y", "qo`y"],
    "buzoq": ["Buqa", "Buzoq", "Buqa (Taurus)", "Taurus", "♉", "buzoq", "buqa"],
    "egizak": ["Egizak", "Egizaklar", "Egizaklar (Gemini)", "Gemini", "♊", "egizak", "egizaklar"],
    "qisqichbaqa": ["Qisqichbaqa", "Qisqichbaqa (Cancer)", "Cancer", "♋", "qisqichbaqa"],
    "arslon": ["Arslon", "Sher", "Sher (Leo)", "Leo", "♌", "arslon", "sher"],
    "sunbula": ["Sunbula", "Qiz", "Qiz (Virgo)", "Virgo", "♍", "sunbula", "qiz"],
    "tarozi": ["Tarozi", "Tarozi (Libra)", "Libra", "♎", "tarozi"],
    "chayon": ["Chayon", "Chayonlar", "Chayonlar (Scorpio)", "Scorpio", "♏", "chayon", "chayonlar"],
    "oqotar": ["O'qotar", "Yoy", "Yoy (Sagittarius)", "Sagittarius", "♐", "oqotar", "yoy"],
    "tog_echkisi": ["Tog' echkisi", "Tog' echkisi (Capricorn)", "Capricorn", "♑", "tog echkisi", "tog' echkisi", "togʻ echkisi"],
    "qovga": ["Qovg'a", "Qovunchi", "Qovunchi (Aquarius)", "Aquarius", "♒", "qovga", "qovg'a", "qovgʻa", "qovunchi"],
    "baliq": ["Baliq", "Baliq (Pisces)", "Pisces", "♓", "baliq"],
}


ZODIAC_NAME_TO_KEY = {}
for key, names in ZODIAC_KEY_TO_NAMES.items():
    for name in names:
        ZODIAC_NAME_TO_KEY[name.lower().replace('’', "'").replace('`', "'").replace('ʻ', "'")] = key


def normalize_zodiac_name(value):
    """Burj nomini canonical kalitga aylantirish uchun yordamchi."""
    if not value:
        return None

    text = str(value)
    text = text.replace('’', "'").replace('`', "'").replace('ʻ', "'")
    text = text.replace('♈', '').replace('♉', '').replace('♊', '')
    text = text.replace('♋', '').replace('♌', '').replace('♍', '')
    text = text.replace('♎', '').replace('♏', '').replace('♐', '')
    text = text.replace('♑', '').replace('♒', '').replace('♓', '')
    text = text.replace('(', ' ').replace(')', ' ')
    text = text.lower().strip()
    text = ' '.join(text.split())

    return ZODIAC_NAME_TO_KEY.get(text) or ZODIAC_NAME_TO_KEY.get(text.replace("'", ''))


async def search_users_by_zodiac(telegram_id, filters):
    """
    Burj mosligiga qarab foydalanuvchilarni qidirish.
    filters: {
        'zodiac_names': [...],  # Mos burjlar nomlari ro'yxati
        'zodiac_keys': [...],   # Mos burjlar kalitlari (barcha nom variantlarini yig'ish uchun)
        'gender': 'erkak'|'ayol'  # ixtiyoriy
    }
    """
    conn = await get_db()
    try:
        blocked_ids = await conn.fetch(
            "SELECT blocked FROM blocks WHERE blocker = $1 UNION SELECT blocker FROM blocks WHERE blocked = $1",
            telegram_id
        )
        excluded = [r["blocked"] for r in blocked_ids] + [telegram_id]

        zodiac_keys = filters.get("zodiac_keys", [])
        zodiac_names = filters.get("zodiac_names", [])

        all_names = set()

        # Berilgan kalitlarni canonical nom variantlariga aylantiramiz
        if zodiac_keys:
            for key in zodiac_keys:
                names = ZODIAC_KEY_TO_NAMES.get(key, [])
                all_names.update(names)

        # Berilgan nomlardan canonical kalitlarni topamiz va ularni ham kengaytiramiz
        for name in zodiac_names:
            key = normalize_zodiac_name(name)
            if key:
                all_names.update(ZODIAC_KEY_TO_NAMES.get(key, []))
            else:
                all_names.add(name)

        # Agar oldin faqat canonical kalitlar berilgan bo'lsa, ularni ham to'liq variantlariga kengaytiramiz
        if not all_names:
            for key in zodiac_keys:
                all_names.update(ZODIAC_KEY_TO_NAMES.get(key, []))

        zodiac_names = list(all_names)

        if not zodiac_names:
            return []

        query = """
            SELECT telegram_id, username, full_name, gender, age, city, about, interests, zodiac, goals, photo_file_id, photo_base64
            FROM users
            WHERE telegram_id != ALL($1::bigint[])
            AND is_active = TRUE
            AND zodiac IS NOT NULL
        """
        params = [excluded]
        idx = 2

        # Mos burjlardan biri bilan zodiac mos kelishini tekshirish
        # Har bir zodiac_name uchun ILIKE shartlari yozamiz
        like_conditions = []
        for name in zodiac_names:
            like_conditions.append(f"zodiac ILIKE ${idx}")
            params.append(f"%{name}%")
            idx += 1

        if like_conditions:
            query += " AND (" + " OR ".join(like_conditions) + ")"

        if filters.get("gender"):
            query += f" AND gender = ${idx}"
            params.append(filters["gender"])
            idx += 1

        query += " LIMIT 50"
        rows = await conn.fetch(query, *params)

        match_rows = await conn.fetch(
            "SELECT user1, user2 FROM matches WHERE user1 = $1 OR user2 = $1",
            telegram_id
        )
        match_ids = set()
        for mr in match_rows:
            other = mr['user1'] if mr['user2'] == telegram_id else mr['user2']
            match_ids.add(other)

        result = []
        for row in rows:
            user = dict(row)
            user['can_write'] = user['telegram_id'] in match_ids
            result.append(user)
        return result
    finally:
        await conn.close()


async def add_like(from_user, to_user):
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO likes (from_user, to_user) VALUES ($1, $2) ON CONFLICT DO NOTHING",
            from_user, to_user
        )
        # Check mutual like
        mutual = await conn.fetchrow(
            "SELECT id FROM likes WHERE from_user = $1 AND to_user = $2",
            to_user, from_user
        )
        if mutual:
            u1, u2 = min(from_user, to_user), max(from_user, to_user)
            await conn.execute(
                "INSERT INTO matches (user1, user2) VALUES ($1, $2) ON CONFLICT DO NOTHING",
                u1, u2
            )
            return True  # Match!
        return False
    finally:
        await conn.close()


async def get_match_id(user1, user2):
    conn = await get_db()
    try:
        u1, u2 = min(user1, user2), max(user1, user2)
        row = await conn.fetchrow(
            "SELECT id FROM matches WHERE user1 = $1 AND user2 = $2",
            u1, u2
        )
        return row['id'] if row else None
    finally:
        await conn.close()


async def block_user(blocker, blocked):
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO blocks (blocker, blocked) VALUES ($1, $2) ON CONFLICT DO NOTHING",
            blocker, blocked
        )
    finally:
        await conn.close()


async def get_all_users():
    conn = await get_db()
    try:
        rows = await conn.fetch(
            "SELECT telegram_id, username, full_name, gender, age, city, about, interests, zodiac, goals, photo_file_id, photo_base64, invited_friends, created_at "
            "FROM users WHERE is_active = TRUE ORDER BY created_at DESC"
        )
        return [dict(row) for row in rows]
    finally:
        await conn.close()


async def get_user_stats():
    conn = await get_db()
    try:
        row = await conn.fetchrow(
            "SELECT COUNT(*) AS total, "
            "COUNT(*) FILTER (WHERE gender = 'erkak') AS male, "
            "COUNT(*) FILTER (WHERE gender = 'ayol') AS female, "
            "AVG(age) AS avg_age "
            "FROM users "
            "WHERE is_active = TRUE"
        )
        return dict(row) if row else {'total': 0, 'male': 0, 'female': 0, 'avg_age': None}
    finally:
        await conn.close()


async def get_top_cities(limit=10):
    conn = await get_db()
    try:
        rows = await conn.fetch(
            "SELECT city, COUNT(*) AS count FROM users "
            "WHERE city IS NOT NULL AND city <> '' AND is_active = TRUE "
            "GROUP BY city ORDER BY count DESC LIMIT $1",
            limit
        )
        return [dict(row) for row in rows]
    finally:
        await conn.close()


async def can_write(from_user, to_user):
    """Allow messaging only if match exists."""
    conn = await get_db()
    try:
        match = await conn.fetchrow(
            "SELECT id FROM matches WHERE (user1 = $1 AND user2 = $2) OR (user1 = $2 AND user2 = $1)",
            from_user, to_user
        )
        return match is not None
    finally:
        await conn.close()


async def increment_super_like_usage(from_user):
    conn = await get_db()
    try:
        await conn.execute(
            "UPDATE users SET super_likes_used = COALESCE(super_likes_used, 0) + 1 WHERE telegram_id = $1",
            from_user
        )
    finally:
        await conn.close()


# ========== CHAT & MATCH FUNCTIONS ==========

async def get_pending_likes(telegram_id):
    conn = await get_db()
    try:
        rows = await conn.fetch("""
            SELECT u.telegram_id, u.username, u.full_name, u.gender, u.age, u.city,
                   u.interests, u.zodiac, u.goals, u.photo_file_id, u.photo_base64, l.created_at
            FROM likes l
            JOIN users u ON u.telegram_id = l.from_user
            WHERE l.to_user = $1
            AND NOT EXISTS (
                SELECT 1 FROM matches m
                WHERE (m.user1 = l.from_user AND m.user2 = l.to_user)
                OR (m.user1 = l.to_user AND m.user2 = l.from_user)
            )
            ORDER BY l.created_at DESC
        """, telegram_id)
        return [dict(r) for r in rows]
    finally:
        await conn.close()


async def accept_like(telegram_id, from_user):
    conn = await get_db()
    try:
        like = await conn.fetchrow(
            "SELECT id FROM likes WHERE from_user = $1 AND to_user = $2",
            from_user, telegram_id
        )
        if not like:
            return None

        u1, u2 = min(from_user, telegram_id), max(from_user, telegram_id)
        row = await conn.fetchrow(
            "INSERT INTO matches (user1, user2) VALUES ($1, $2) ON CONFLICT DO NOTHING RETURNING id",
            u1, u2
        )
        if not row:
            row = await conn.fetchrow(
                "SELECT id FROM matches WHERE user1 = $1 AND user2 = $2", u1, u2
            )
        return row['id'] if row else None
    finally:
        await conn.close()


async def reject_like(telegram_id, from_user):
    conn = await get_db()
    try:
        result = await conn.execute(
            "DELETE FROM likes WHERE from_user = $1 AND to_user = $2",
            from_user, telegram_id
        )
        return result == 'DELETE 1'
    finally:
        await conn.close()


async def get_matches(telegram_id):
    conn = await get_db()
    try:
        rows = await conn.fetch("""
            SELECT m.id as match_id, m.created_at as matched_at,
                   u.telegram_id, u.username, u.full_name, u.gender, u.age, u.city,
                   u.interests, u.zodiac, u.goals, u.photo_file_id, u.photo_base64
            FROM matches m
            JOIN users u ON (
                CASE
                    WHEN m.user1 = $1 THEN m.user2 = u.telegram_id
                    ELSE m.user1 = u.telegram_id
                END
            )
            WHERE m.user1 = $1 OR m.user2 = $1
            ORDER BY m.created_at DESC
        """, telegram_id)
        return [dict(r) for r in rows]
    finally:
        await conn.close()


async def create_match(user1, user2):
    conn = await get_db()
    try:
        u1, u2 = min(user1, user2), max(user1, user2)
        row = await conn.fetchrow(
            "INSERT INTO matches (user1, user2) VALUES ($1, $2) ON CONFLICT DO NOTHING RETURNING id",
            u1, u2
        )
        if not row:
            row = await conn.fetchrow(
                "SELECT id FROM matches WHERE user1 = $1 AND user2 = $2", u1, u2
            )
        return row['id'] if row else None
    finally:
        await conn.close()


async def get_chat_messages(match_id, limit=50):
    conn = await get_db()
    try:
        rows = await conn.fetch(
            "SELECT * FROM chat_messages WHERE match_id = $1 ORDER BY created_at DESC LIMIT $2",
            match_id, limit
        )
        return [dict(r) for r in rows][::-1]
    finally:
        await conn.close()


async def send_chat_message(match_id, sender_id, message):
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO chat_messages (match_id, sender_id, message) VALUES ($1, $2, $3)",
            match_id, sender_id, message
        )
        return True
    except Exception:
        return False
    finally:
        await conn.close()


async def mark_messages_read(match_id, reader_id):
    conn = await get_db()
    try:
        await conn.execute(
            "UPDATE chat_messages SET is_read = TRUE WHERE match_id = $1 AND sender_id != $2",
            match_id, reader_id
        )
    finally:
        await conn.close()


# ========== ESKI REFERRAL FUNCTIONS (deprecated) ==========

async def register_invite(inviter_id, invited_id):
    """Deprecated - yangi process_referral ishlating"""
    return await process_referral(inviter_id, invited_id)


async def get_invite_count(telegram_id):
    conn = await get_db()
    try:
        row = await conn.fetchrow(
            "SELECT referral_count FROM referral_rewards WHERE telegram_id = $1", telegram_id
        )
        return row["referral_count"] if row else 0
    finally:
        await conn.close()


async def set_group_subscribed(telegram_id, subscribed=True):
    conn = await get_db()
    try:
        await conn.execute(
            "UPDATE users SET group_subscribed = $1 WHERE telegram_id = $2",
            subscribed, telegram_id
        )
        return True
    except Exception:
        return False
    finally:
        await conn.close()


async def get_group_subscribed(telegram_id):
    conn = await get_db()
    try:
        row = await conn.fetchrow(
            "SELECT group_subscribed, friends_invited FROM users WHERE telegram_id = $1",
            telegram_id
        )
        if row:
            return {'group_subscribed': row['group_subscribed'], 'friends_invited': row['friends_invited']}
        return {'group_subscribed': False, 'friends_invited': 0}
    finally:
        await conn.close()


async def get_group_invite_count(telegram_id):
    """Guruhga taklif qilinganlar sonini olish"""
    conn = await get_db()
    try:
        row = await conn.fetchrow(
            "SELECT COUNT(*) as count FROM group_invites WHERE inviter_id = $1",
            telegram_id
        )
        return row['count'] if row else 0
    finally:
        await conn.close()


async def get_group_invitees(telegram_id):
    """Guruhga taklif qilinganlar ro'yxatini olish"""
    conn = await get_db()
    try:
        rows = await conn.fetch("""
            SELECT u.telegram_id, u.full_name, u.username
            FROM group_invites gi
            JOIN users u ON u.telegram_id = gi.invited_id
            WHERE gi.inviter_id = $1
            ORDER BY gi.invited_at DESC
        """, telegram_id)
        return [dict(r) for r in rows]
    finally:
        await conn.close()


async def record_group_invite(inviter_id, invited_id):
    """Guruhga odam qo'shishni qayd etish"""
    conn = await get_db()
    try:
        await conn.execute("""
            INSERT INTO group_invites (inviter_id, invited_id)
            VALUES ($1, $2)
            ON CONFLICT DO NOTHING
        """, inviter_id, invited_id)
        return True, "Guruhga odam qo'shildi."
    except Exception as e:
        return False, str(e)
    finally:
        await conn.close()


async def record_group_join(telegram_id, invited_by=None):
    """Guruhga a'zo bo'lishni qayd etish"""
    conn = await get_db()
    try:
        await conn.execute("""
            INSERT INTO group_members (telegram_id, invited_by)
            VALUES ($1, $2)
            ON CONFLICT (telegram_id) DO NOTHING
        """, telegram_id, invited_by)
    except Exception:
        pass
    finally:
        await conn.close()



# ========== YANGI FUNKSIYALAR ==========

# Kunlik tavsiyalar
async def generate_daily_recommendations(user_id, count=5):
    """Foydalanuvchi uchun kunlik tavsiyalarni generatsiya qilish."""
    conn = await get_db()
    try:
        today = date.today()
        user = await get_user(user_id)
        if not user:
            return []
        
        # Bugungi tavsiyalar mavjudmi tekshirish
        existing = await conn.fetch(
            "SELECT recommended_user_id FROM daily_recommendations WHERE user_id = $1 AND recommendation_date = $2",
            user_id, today
        )
        
        if len(existing) >= count:
            # Allaqachon mavjud tavsiyalarni qaytarish
            rec_ids = [row['recommended_user_id'] for row in existing]
            users = []
            for rec_id in rec_ids[:count]:
                rec_user = await get_user(rec_id)
                if rec_user:
                    users.append(rec_user)
            return users
        
        # Yangi tavsiyalar generatsiya qilish
        # Burj mosligiga qarab, umumiy qiziqishlarga qarab
        opposite_gender = 'ayol' if user.get('gender') == 'erkak' else 'erkak'
        
        # Blok qilinganlarni exclude qilish
        blocked_ids = await conn.fetch(
            "SELECT blocked FROM blocks WHERE blocker = $1 UNION SELECT blocker FROM blocks WHERE blocked = $1",
            user_id
        )
        excluded = [r["blocked"] for r in blocked_ids] + [user_id]
        
        # Allaqachon tavsiya qilinganlarni exclude qilish
        already_rec = [row['recommended_user_id'] for row in existing]
        excluded.extend(already_rec)
        
        query = """
            SELECT telegram_id, username, full_name, gender, age, city, about, interests, zodiac, goals, photo_file_id, photo_base64
            FROM users
            WHERE telegram_id != ALL($1::bigint[])
            AND is_active = TRUE
            AND gender = $2
            ORDER BY random()
            LIMIT $3
        """
        
        rows = await conn.fetch(query, excluded, opposite_gender, count)
        
        # Tavsiyalarni saqlash
        for row in rows:
            await conn.execute(
                """INSERT INTO daily_recommendations (user_id, recommended_user_id, recommendation_date)
                   VALUES ($1, $2, $3) ON CONFLICT DO NOTHING""",
                user_id, row['telegram_id'], today
            )
        
        return [dict(row) for row in rows]
    finally:
        await conn.close()


async def mark_recommendation_viewed(user_id, recommended_user_id):
    """Tavsiyani ko'rilgan deb belgilash."""
    conn = await get_db()
    try:
        await conn.execute(
            """UPDATE daily_recommendations SET viewed = TRUE 
               WHERE user_id = $1 AND recommended_user_id = $2""",
            user_id, recommended_user_id
        )
    finally:
        await conn.close()


async def mark_recommendation_liked(user_id, recommended_user_id):
    """Tavsiyaga like bosilganini belgilash."""
    conn = await get_db()
    try:
        await conn.execute(
            """UPDATE daily_recommendations SET liked = TRUE 
               WHERE user_id = $1 AND recommended_user_id = $2""",
            user_id, recommended_user_id
        )
    finally:
        await conn.close()


# Profil ko'rishlar
async def record_profile_view(viewer_id, viewed_user_id):
    """Profil ko'rilganini yozib qo'yish."""
    if viewer_id == viewed_user_id:
        return
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO profile_views (viewer_id, viewed_user_id) VALUES ($1, $2)",
            viewer_id, viewed_user_id
        )
    finally:
        await conn.close()


async def get_profile_viewers(user_id, limit=20):
    """Kim meni ko'rdi - oxirgi ko'rganlar ro'yxati."""
    conn = await get_db()
    try:
        rows = await conn.fetch(
            """SELECT DISTINCT ON (pv.viewer_id) 
                   u.telegram_id, u.full_name, u.age, u.city, u.photo_file_id, u.photo_base64,
                   pv.viewed_at
               FROM profile_views pv
               JOIN users u ON u.telegram_id = pv.viewer_id
               WHERE pv.viewed_user_id = $1 AND u.is_active = TRUE
               ORDER BY pv.viewer_id, pv.viewed_at DESC
               LIMIT $2""",
            user_id, limit
        )
        return [dict(row) for row in rows]
    finally:
        await conn.close()


# Burj moslik hisoblash
async def calculate_zodiac_compatibility(user1_zodiac, user2_zodiac):
    """Ikki burj orasida moslik foizini hisoblash."""
    from bot import ZODIAC_COMPATIBILITY, get_zodiac_key
    
    key1 = get_zodiac_key(user1_zodiac)
    key2 = get_zodiac_key(user2_zodiac)
    
    if not key1 or not key2:
        return 50  # Default
    
    if key1 == key2:
        return 85  # Bir xil burj
    
    compat = ZODIAC_COMPATIBILITY.get(key1, {})
    mos = compat.get('mos', [])
    qiyin = compat.get('qiyin', [])
    
    if key2 in mos:
        return 90  # Juda mos
    elif key2 in qiyin:
        return 40  # Qiyin
    else:
        return 65  # O'rtacha


async def get_zodiac_compatibility_score(user1_id, user2_id):
    """Ikki foydalanuvchi orasida burj mosligini olish yoki hisoblash."""
    conn = await get_db()
    try:
        # Keshdan olish
        u1, u2 = min(user1_id, user2_id), max(user1_id, user2_id)
        cached = await conn.fetchrow(
            "SELECT compatibility_score FROM zodiac_compatibility_cache WHERE user1_id = $1 AND user2_id = $2",
            u1, u2
        )
        
        if cached:
            return cached['compatibility_score']
        
        # Hisoblash
        user1 = await get_user(user1_id)
        user2 = await get_user(user2_id)
        
        if not user1 or not user2:
            return 50
        
        score = await calculate_zodiac_compatibility(user1.get('zodiac'), user2.get('zodiac'))
        
        # Keshga saqlash
        await conn.execute(
            """INSERT INTO zodiac_compatibility_cache (user1_id, user2_id, compatibility_score)
               VALUES ($1, $2, $3) ON CONFLICT (user1_id, user2_id) DO UPDATE 
               SET compatibility_score = EXCLUDED.compatibility_score, calculated_at = NOW()""",
            u1, u2, score
        )
        
        return score
    finally:
        await conn.close()


# Streak badge'lar
async def check_and_award_streak_badges(user_id, streak):
    """Streak badge'larni tekshirish va berish."""
    conn = await get_db()
    try:
        badges = []
        
        # 3 kunlik streak
        if streak >= 3:
            await conn.execute(
                """INSERT INTO streak_badges (user_id, badge_type, badge_level)
                   VALUES ($1, 'fire_streak', 3)
                   ON CONFLICT (user_id, badge_type) 
                   DO UPDATE SET badge_level = GREATEST(streak_badges.badge_level, 3), earned_at = NOW()""",
                user_id
            )
            badges.append({'type': 'fire_streak', 'level': 3, 'emoji': '🔥'})
        
        # 7 kunlik streak
        if streak >= 7:
            await conn.execute(
                """INSERT INTO streak_badges (user_id, badge_type, badge_level)
                   VALUES ($1, 'fire_streak', 7)
                   ON CONFLICT (user_id, badge_type) 
                   DO UPDATE SET badge_level = GREATEST(streak_badges.badge_level, 7), earned_at = NOW()""",
                user_id
            )
            badges.append({'type': 'fire_streak', 'level': 7, 'emoji': '🔥🔥'})
        
        # 30 kunlik streak
        if streak >= 30:
            await conn.execute(
                """INSERT INTO streak_badges (user_id, badge_type, badge_level)
                   VALUES ($1, 'fire_streak', 30)
                   ON CONFLICT (user_id, badge_type) 
                   DO UPDATE SET badge_level = GREATEST(streak_badges.badge_level, 30), earned_at = NOW()""",
                user_id
            )
            badges.append({'type': 'fire_streak', 'level': 30, 'emoji': '🔥🔥🔥'})
        
        return badges
    finally:
        await conn.close()


async def get_user_badges(user_id):
    """Foydalanuvchining barcha badge'larini olish."""
    conn = await get_db()
    try:
        rows = await conn.fetch(
            "SELECT badge_type, badge_level, earned_at FROM streak_badges WHERE user_id = $1 ORDER BY earned_at DESC",
            user_id
        )
        return [dict(row) for row in rows]
    finally:
        await conn.close()


# Profil Boost
async def activate_boost(user_id, boost_type='free', duration_minutes=30):
    """Profil boost ni aktivlashtirish."""
    conn = await get_db()
    try:
        now = datetime.now()
        expires = now + timedelta(minutes=duration_minutes)
        
        # Boost tarixiga yozish
        await conn.execute(
            """INSERT INTO boost_history (user_id, boost_type, boost_duration, activated_at, expires_at)
               VALUES ($1, $2, $3, $4, $5)""",
            user_id, boost_type, duration_minutes, now, expires
        )
        
        # Foydalanuvchi boost_until ni yangilash
        await conn.execute(
            "UPDATE users SET boost_until = $1 WHERE telegram_id = $2",
            expires, user_id
        )
        
        return {'success': True, 'expires_at': expires.isoformat()}
    finally:
        await conn.close()


async def is_boosted(user_id):
    """Foydalanuvchi hozir boost holatidami tekshirish."""
    conn = await get_db()
    try:
        row = await conn.fetchrow(
            "SELECT boost_until FROM users WHERE telegram_id = $1",
            user_id
        )
        if row and row['boost_until']:
            return row['boost_until'] > datetime.now()
        return False
    finally:
        await conn.close()


async def get_boost_status(user_id):
    """Boost statusini olish."""
    conn = await get_db()
    try:
        row = await conn.fetchrow(
            "SELECT boost_until FROM users WHERE telegram_id = $1",
            user_id
        )
        
        if row and row['boost_until']:
            is_active = row['boost_until'] > datetime.now()
            return {
                'is_boosted': is_active,
                'boost_until': row['boost_until'].isoformat() if is_active else None
            }
        
        return {'is_boosted': False, 'boost_until': None}
    finally:
        await conn.close()


# Guruhga qo'shish (referral)
async def record_group_join(telegram_id, invited_by=None):
    """Guruhga a'zo bo'lganini qayd etish."""
    conn = await get_db()
    try:
        await conn.execute(
            """INSERT INTO group_members (telegram_id, invited_by, joined_at)
               VALUES ($1, $2, NOW())
               ON CONFLICT (telegram_id) DO NOTHING""",
            telegram_id, invited_by
        )
    finally:
        await conn.close()


async def record_group_invite(inviter_id, invited_id):
    """Guruhga odam qo'shganini qayd etish va mukofot berish."""
    conn = await get_db()
    try:
        # Avval bu odam qo'shilganini tekshirish
        existing = await conn.fetchrow(
            "SELECT id FROM group_invites WHERE inviter_id = $1 AND invited_id = $2",
            inviter_id, invited_id
        )
        
        if existing:
            return False, "Bu odam allaqachon qo'shilgan."
        
        # O'zini o'zi qo'shmaslikni tekshirish
        if inviter_id == invited_id:
            return False, "O'zingizni qo'sha olmaysiz."
        
        # Qo'shilishni saqlash
        await conn.execute(
            """INSERT INTO group_invites (inviter_id, invited_id, invited_at)
               VALUES ($1, $2, NOW())""",
            inviter_id, invited_id
        )
        
        # Referral count ni oshirish
        await conn.execute("""
            INSERT INTO referral_rewards (telegram_id, referral_count, updated_at)
            VALUES ($1, 1, NOW())
            ON CONFLICT (telegram_id) DO UPDATE SET
                referral_count = referral_rewards.referral_count + 1,
                updated_at = NOW()
        """, inviter_id)
        
        # Count olish va mukofot berish
        row = await conn.fetchrow(
            "SELECT referral_count FROM referral_rewards WHERE telegram_id = $1",
            inviter_id
        )
        count = row['referral_count'] if row else 0
        
        # 5 ta = 1 hafta, 10 ta = 1 oy
        if count == 5:
            until = datetime.now() + timedelta(days=7)
            await conn.execute(
                "UPDATE referral_rewards SET unlimited_until = $1 WHERE telegram_id = $2",
                until, inviter_id
            )
            return True, f"🎉 Tabriklaymiz! {count} ta odam guruhga qo'shdingiz. 1 hafta limitsiz foydalanish!"
        elif count == 10:
            until = datetime.now() + timedelta(days=30)
            await conn.execute(
                "UPDATE referral_rewards SET unlimited_until = $1 WHERE telegram_id = $2",
                until, inviter_id
            )
            return True, f"🎉 Ajoyib! {count} ta odam guruhga qo'shdingiz. 1 oy limitsiz foydalanish!"
        
        return True, f"✅ Guruhga {count} ta odam qo'shildi. 5 ta: 1 hafta, 10 ta: 1 oy limitsiz."
    finally:
        await conn.close()
