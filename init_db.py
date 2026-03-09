import asyncio
from core.db import engine, Base
from core.models import Asset, RawEvent, ScoredIntelligence

async def init_models():
    async with engine.begin() as conn:
        print("Initializing tables (Dropping existing ones to rebuild)...")
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    print("Database module (PostgreSQL tables) successfully initialized.")

if __name__ == "__main__":
    asyncio.run(init_models())