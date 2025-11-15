from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from .config import get_settings


_mongo_client: AsyncIOMotorClient | None = None


def get_mongo_client() -> AsyncIOMotorClient | None:
    """Get MongoDB client, return None if connection fails (non-blocking)."""
    global _mongo_client
    if _mongo_client is None:
        try:
            settings = get_settings()
            # Create client with short timeout, don't test connection synchronously
            _mongo_client = AsyncIOMotorClient(
                settings.mongo_url, 
                serverSelectionTimeoutMS=2000,
                connectTimeoutMS=2000
            )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"MongoDB connection failed: {e}. Continuing without database.")
            _mongo_client = None
    return _mongo_client


def get_database() -> AsyncIOMotorDatabase | None:
    """Get database instance, return None if MongoDB unavailable."""
    try:
        client = get_mongo_client()
        if client is None:
            return None
        settings = get_settings()
        return client[settings.mongo_db_name]
    except Exception:
        return None

