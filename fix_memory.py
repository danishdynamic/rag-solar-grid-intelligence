import asyncio
import asyncpg

# 🎯 FIXED: Updated to match your secure energy admin credentials and port 5433
DATABASE_URL = "postgresql://energy_admin:grid_secure_password@localhost:5433/grid_intelligence"

SQL_COMMAND = """
-- 1. Create the conversational memory table safely
CREATE TABLE IF NOT EXISTS chat_history (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL, 
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Index the session ID column
CREATE INDEX IF NOT EXISTS idx_chat_history_session_id ON chat_history (session_id);
"""

async def run():
    # Splitting the URL to mask the password in logs while showing the target host/db
    target = DATABASE_URL.split("@")[-1]
    print(f"⏳ Connecting to database at {target}...")
    
    conn = await asyncpg.connect(DATABASE_URL)
    print("🚀 Injecting chat_history table setup...")
    await conn.execute(SQL_COMMAND)
    print("✅ Success! chat_history table and indexes are live.")
    await conn.close()

if __name__ == "__main__":
    asyncio.run(run())