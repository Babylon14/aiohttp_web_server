import asyncio
import aiohttp


'''Асинхронная ТОЧКА ВХОДА'''
async def main():
    async with aiohttp.ClientSession() as session:
        response = await session.post(
            url="http://localhost:8081/announcements/",
            json={
                "headline": "Нефть!",
                "description": "нефть",
                "owner": "нееееефть"}
            )
        
        print(response.status)
        print(await response.json())
        

asyncio.run(main()) # Запуск цикла событий

