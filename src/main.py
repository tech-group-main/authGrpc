import asyncio
from src.database import engine
from sqlalchemy import text

async def test_connection():
    if engine is None:
        raise RuntimeError("Engine is None")

    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT 1"))
        print("DB OK:", result.scalar())


def main():
    print("Hello from auth!")
    asyncio.run(test_connection())


if __name__ == "__main__":
    main()
