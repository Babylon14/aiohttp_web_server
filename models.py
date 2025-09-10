import os
from datetime import datetime
from sqlalchemy import Integer, String, DateTime, func, UniqueConstraint
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, mapped_column, MappedColumn

from dotenv import load_dotenv


load_dotenv()

POSTGRES_DB=os.getenv("POSTGRES_DB")
POSTGRES_USER=os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD=os.getenv("POSTGRES_PASSWORD")
POSTGRES_HOST=os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT=os.getenv("POSTGRES_PORT", "5434")

if not all([POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST, POSTGRES_PORT]):
    raise ValueError("Не все переменные окружения были установлены!")

ASYNC_DSN = (
    f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@"
    f"{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)

# Создание сессии и подключение к движку
engine = create_async_engine(ASYNC_DSN)
AsyncSession = async_sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase, AsyncAttrs):
    pass


class Announcement(Base):
    '''Модель Объявления'''
    __tablename__ = "announcements"

    __table_args__ = (
        UniqueConstraint("headline", "owner", name="uniqe_headline_owner"),
    )

    id: MappedColumn[int] = mapped_column(Integer, primary_key=True)
    headline: MappedColumn[str] = mapped_column(String, name="headline")
    description: MappedColumn[str] = mapped_column(String, name="description")
    created_at: MappedColumn[datetime] = mapped_column(DateTime, server_default=func.now())
    owner: MappedColumn[str] = mapped_column(String, name="owner")

    @property
    def id_json(self):
        return {"id": self.id}
    
    @property
    def json_format(self):
        return {
            "id": self.id,
            "headline": self.headline,
            "description": self.description,
            "created_at": self.created_at.timestamp(),
            "owner": self.owner,
        }


# Выполняем регистрацию закрытия движка
async def close_orm():
    await engine.dispose()

