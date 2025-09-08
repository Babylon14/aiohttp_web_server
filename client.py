import asyncio
import aiohttp


'''Асинхронная ТОЧКА ВХОДА'''
async def main():
    async with aiohttp.ClientSession() as session:
        async with session.post(
            url="http://localhost:8080/start/228847184?params1=5&params2=hello",
            json={"name": "Андрей", "age": 29, "password": "qwerty32"},
            headers={"token": "dhkhfwelifgicbd"}
            ) as resp:

            print(await resp.json())
            print(resp.status)


asyncio.run(main()) # Запуск цикла событий

