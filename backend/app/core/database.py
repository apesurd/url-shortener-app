from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

client: AsyncIOMotorClient = None
database = None


async def connect_to_mongo():
    """Create database connection"""
    global client, database
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    database = client[settings.DATABASE_NAME]
    
    # Create indexes for multi-tenancy and performance
    await create_indexes()
    print("Connected to MongoDB")


async def close_mongo_connection():
    """Close database connection"""
    global client
    if client:
        client.close()
        print("Disconnected from MongoDB")


async def get_database():
    """Get database instance"""
    return database


async def create_indexes():
    """Create necessary indexes for performance and multi-tenancy"""
    if database is None:
        return
    
    # Organizations collection indexes
    await database.organizations.create_index("slug", unique=True)
    await database.organizations.create_index("created_at")
    
    # Users collection indexes
    await database.users.create_index([("email", 1), ("organization_id", 1)], unique=True)
    await database.users.create_index("organization_id")
    await database.users.create_index("created_at")
    
    # URLs collection indexes
    await database.urls.create_index([("short_code", 1), ("organization_id", 1)], unique=True)
    await database.urls.create_index("organization_id")
    await database.urls.create_index("user_id")
    await database.urls.create_index("created_at")
    await database.urls.create_index("expires_at")