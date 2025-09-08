'''Инициализация Базы Данных'''
from models import Base, engine


async def create_tables():
    '''Создание таблиц в БД'''
    async with engine.begin() as conn:
        print("Создаем таблицы...")
        await conn.run_sync(Base.metadata.create_all)
        print("Таблицы успешно созданы!")

async def drop_tables():
    '''Удаление таблиц из БД'''
    async with engine.begin() as conn:
        print("Удаляем таблицы...")
        await conn.run_sync(Base.metadata.drop_all)
        print("Таблицы успешно удалены!")


if __name__ == "__main__":
    import sys
    import asyncio
    
    if len(sys.argv) > 1 and sys.argv[1] == "drop":
        asyncio.run(drop_tables())
    else:
        asyncio.run(create_tables())

        