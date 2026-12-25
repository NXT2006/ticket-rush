from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.settings import settings

engine = create_async_engine(
    settings.database_url,
    pool_pre_ping=True,
    # pool_size=10    # need to tune this value later during load testing
)

SessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False    # SQLAlchemy forgets loaded values after commit; this keeps them
)

async def get_db() -> AsyncSession:
    async with SessionLocal() as session:
        yield session