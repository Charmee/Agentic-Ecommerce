
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from backend.config import settings

async def main():
    engine = create_async_engine(settings.DATABASE_URL)

    try:
        async with engine.connect() as conn:
            print("PostgreSQL connection successful!")

    except Exception as e:
        print("Database connection failed:", e)

    finally:
        await engine.dispose()

asyncio.run(main())
