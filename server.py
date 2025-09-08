from aiohttp import web


app = web.Application()

async def cmd_start(request: web.Request):
    '''Получаем все параметры'''
    some_id = int(request.match_info["some_id"])
    json_data = await request.json()
    qs = request.query
    headers = request.headers
    
    '''Выводим их'''
    print(f"{some_id=}")
    print(f"{json_data=}")
    print(f"{qs=}")
    print(f"{headers=}")

    http_response = web.json_response({"Ответ": "Привет мир!"})
    return http_response


'''Маршрутизация'''   
app.add_routes([
        web.post(r"/start/{some_id:\d+}", cmd_start)
        ]
) 

web.run_app(app, port=8080) # Запуск event loop(цикла событий)

