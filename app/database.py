import os
import re
import asyncpg
from typing import Any, List, Dict

# Fallback to standard local credentials if DATABASE_URL environment variable isn't set
DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/solar_rag"
)


class DatabasePool:
    def __init__(self):
        self.pool: asyncpg.Pool | None = None

    async def connect(self):
        """Initializes the underlying asyncpg connection pool."""
        if not self.pool:
            self.pool = await asyncpg.create_pool(DATABASE_URL, min_size=5, max_size=20)
            print("💾 PostgreSQL connection pool established.")

    async def disconnect(self):
        """Gracefully closes down the connection pool."""
        if self.pool:
            await self.pool.close()
            print("💾 PostgreSQL connection pool disconnected.")

    def _convert_named_params(
        self, query: str, params: Dict[str, Any]
    ) -> tuple[str, List[Any]]:
        """
        Converts SQL with ':param' formatting into native asyncpg '$1, $2' syntax.
        🎯 FIXED: Safely maps duplicate parameter occurrences without index skipping holes.
        """
        ordered_values = []
        param_map = {}

        def replace_match(match):
            name = match.group(1)
            if name not in param_map:
                ordered_values.append(params[name])
                param_map[name] = len(ordered_values)
            return f"${param_map[name]}"

        # Sequentially evaluate and replace named parameters
        converted_query = re.sub(r":([a-zA-Z0-9_]+)", replace_match, query)
        return converted_query, ordered_values

    async def fetch_all(
        self, query: str, params: Dict[str, Any] = None
    ) -> List[asyncpg.Record]:
        """Runs a query and returns a list of matching records (e.g., SELECT statements)."""
        if self.pool is None:
            await self.connect()
        assert self.pool is not None
        if params:
            query, args = self._convert_named_params(query, params)
            return await self.pool.fetch(query, *args)
        return await self.pool.fetch(query)

    async def execute(self, query: str, params: Dict[str, Any] = None) -> str:
        """Executes a structural command (e.g., INSERT, UPDATE, ALTER)."""
        if self.pool is None:
            await self.connect()
        assert self.pool is not None
        if params:
            query, args = self._convert_named_params(query, params)
            return await self.pool.execute(query, *args)
        return await self.pool.execute(query)


# Global singleton connection handle
db_pool = DatabasePool()
db = db_pool  # Alias for more concise imports in service layers