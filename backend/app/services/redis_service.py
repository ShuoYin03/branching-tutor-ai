import redis.asyncio as redis
from loguru import logger
from app.core.config import settings

class RedisService:
    """Redis service for caching and session management"""
    
    def __init__(self):
        self.redis_client = None
    
    async def connect(self):
        """Connect to Redis"""
        try:
            self.redis_client = redis.from_url(settings.REDIS_URL)
            await self.redis_client.ping()
            logger.info("Redis connected successfully")
        except Exception as error:
            logger.error(f"Redis connection failed: {error}")
            raise error
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis_client:
            await self.redis_client.close()
            logger.info("Redis disconnected")
    
    async def get(self, key: str) -> str:
        """Get value from Redis"""
        if not self.redis_client:
            raise Exception("Redis not connected")
        return await self.redis_client.get(key)
    
    async def set(self, key: str, value: str, ttl: int = None):
        """Set value in Redis"""
        if not self.redis_client:
            raise Exception("Redis not connected")
        
        if ttl:
            await self.redis_client.setex(key, ttl, value)
        else:
            await self.redis_client.set(key, value)
