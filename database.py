import aiosqlite

DB_NAME = "users.db"

async def create_table():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                full_name TEXT,
                joined_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def add_user(user_id: int, full_name: str):
    async with aiosqlite.connect(DB_NAME) as db:
        try:
            await db.execute(
                "INSERT INTO users (id, full_name) VALUES (?, ?)", 
                (user_id, full_name)
            )
            await db.commit()
            return True # Yangi qo'shildi
        except aiosqlite.IntegrityError:
            return False # Allaqachon bor

async def get_stats():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as cursor:
            count = await cursor.fetchone()
            return count[0]

async def get_all_users():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT id FROM users") as cursor:
            # [(123,), (456,)] ko'rinishida qaytadi, bizga list kerak
            users = await cursor.fetchall()
            return [user[0] for user in users]