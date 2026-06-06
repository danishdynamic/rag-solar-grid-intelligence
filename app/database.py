import asyncpg
from app.config import settings

class DatabaseManager:
    def __init__(self):
        self.pool: asyncpg.Pool | None = None

    async def connect(self):
        """Initializes the asyncpg connection pool using config variables."""
        self.pool = await asyncpg.create_pool(settings.DATABASE_URL)

    async def disconnect(self):
        """Gracefully tears down the connection pool."""
        if self.pool:
            await self.pool.close()

# Instantiate the global symbol expected by your services
db = DatabaseManager()