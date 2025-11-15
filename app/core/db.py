from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client: AsyncIOMotorClient | None = None
db = None


async def init_db():
    """Initialize MongoDB connection and create indexes."""
    global client, db
    client = AsyncIOMotorClient(settings.MONGO_URI)
    db = client[settings.DB_NAME]

    await db.users.create_index("username", unique=True)

    print(f"[OK] Connected to MongoDB Atlas: {settings.DB_NAME}")


def get_db():
    """Return the active database connection or raise if not initialized."""
    global db
    if db is None:
        raise RuntimeError("[ERROR] Database not initialized. Call init_db() first.")
    return db
