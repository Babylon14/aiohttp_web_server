import asyncio
import aiohttp


'''Асинхронная ТОЧКА ВХОДА'''
async def main():
    async with aiohttp.ClientSession() as session:
        response = await session.post(
            url="http://localhost:8080/announcements/",
            json={
                "headline": "Продажа техники",
                "description": "Продаем технику для кафе/ресторанов",
                "owner": "ХайКолд"}
            )
        
        print(response.status)
        print(await response.json())
        

asyncio.run(main()) # Запуск цикла событий

