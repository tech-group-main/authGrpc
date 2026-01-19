from sqlalchemy import pool
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base
import uuid

from src.config import DB_HOST, DB_NAME, DB_PASS, DB_PORT, DB_USER, IS_DEV

# Формируем строку подключения
_db_url = (
    f"postgresql+asyncpg://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

print(_db_url)

engine: AsyncEngine | None = None

# Создаем асинхронный движок (только если все переменные окружения установлены)
if all([DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME]):
    engine = create_async_engine(
        _db_url,
        future=True,
        # Disabled for production performance
        echo=IS_DEV,
        # If using Transaction Pooler or Session Pooler, we want to ensure we disable SQLAlchemy client side pooling -
        # https://docs.sqlalchemy.org/en/20/core/pooling.html#switching-pool-implementations
        poolclass=pool.NullPool,
        connect_args={
            "ssl": "require" if not IS_DEV else None,  # Disable SSL for local dev
            "server_settings": {
                "application_name": "octo-api",
            },
            "prepared_statement_name_func": lambda:  f"__asyncpg_{uuid.uuid4()}__",
            "statement_cache_size": 0,
            "prepared_statement_cache_size": 0,
        }
    )
else:
    # Для генерации OpenAPI схемы создаем фиктивный движок
    engine = None


# Базовый класс моделей
Base = declarative_base()

async def get_session() -> AsyncSession:
        return AsyncSession(engine)