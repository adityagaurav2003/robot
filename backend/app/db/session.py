import os
import dotenv
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

dotenv.load_dotenv()                       # loads DATABASE_URL from .env
DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
