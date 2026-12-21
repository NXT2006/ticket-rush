from sqlalchemy.ext.asyncio import create_async_engine
from app import settings

engine = create_async_engine(
    settings.database_url,
    pool_pre_ping=True,
    # pool_size=10    # need to tune this value later during load testing
)