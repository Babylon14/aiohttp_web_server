from aiohttp import web
import json
from sqlalchemy.exc import IntegrityError

from models import AsyncSession, Announcement


routes = web.RouteTableDef()

@routes.get("/")
async def cmd_start(request):
    return web.Response(text="Hello, world!") 


@web.middleware
async def session_middleware(request: web.Request, handler):
    async with AsyncSession() as session:
        request.session = session
        result = await handler(request)
        return result


async def get_announcement_by_id(session, announcement_id: int) -> Announcement:
    '''Получение объявления по ID'''
    announcement = await session.get(Announcement, announcement_id)
    if announcement is None:
        error = json.dumps({"Ошибка": "Объявление не найдено!"})
        raise web.HTTPNotFound(text=error, content_type="application/json")
    else:
        return announcement 


async def add_announcement(session, announcement: Announcement) -> Announcement:
    '''Добавление, изменение объявления'''
    try:
        session.add(announcement)
        await session.commit()
        await session.refresh(announcement)
        return announcement
    except IntegrityError:
        await session.rollback()
        error = json.dumps({"Ошибка": "Такое объявление уже существует!"})
        raise web.HTTPConflict(text=error, content_type="application/json")
    

app = web.Application()
app.add_routes(routes)
app.middlewares.append(session_middleware)


class AnnouncementView(web.View):
    '''Класс-представление Объявления'''

    @property
    def session(self):
        '''Декоратор получения сессии из request-объекта'''
        return self.request.session


    @property
    def announcement_id(self):
        '''Декоратор получения id объявления'''
        return int(self.request.match_info["announcement_id"])


    async def get_announcement(self) -> Announcement:
        '''Функция получения объявления'''
        return await get_announcement_by_id(self.session, self.announcement_id)


    async def get(self):
        '''Получение объявлений'''
        announcement = await self.get_announcement()
        return web.json_response(announcement.json_format)


    async def post(self):
        '''Создание объявлений'''
        json_data = await self.request.json()
        announcement = Announcement(
            headline=json_data["headline"],
            description=json_data["description"],
            owner=json_data["owner"]
        )
        await add_announcement(self.session, announcement)
        return web.json_response(announcement.id_json)


    async def patch(self):
        '''Обновление объявлений'''
        announcement = await self.get_announcement()
        json_data = await self.request.json()

        if "headline" in json_data:
            announcement.headline = json_data["headline"]

        if "description" in json_data:
            announcement.description = json_data["description"]

        if "owner" in json_data:
            announcement.owner = json_data["owner"]
        
        await add_announcement(self.session, announcement)
        return web.json_response(announcement.id_json)


    async def delete(self):
        '''Удаление объявлений'''
        announcement = await self.get_announcement()
        await self.session.delete(announcement)
        await self.session.commit()
        return web.json_response({"Статус": "Объявление успешно удалено!"})


'''Маршрутизация'''   
app.add_routes([
    web.post("/announcements/", AnnouncementView),
    web.get(r"/announcements/{announcement_id:\d+}", AnnouncementView),
    web.patch(r"/announcements/{announcement_id:\d+}", AnnouncementView),
    web.delete(r"/announcements/{announcement_id:\d+}", AnnouncementView)
]) 


web.run_app(app, port=8081) # Запуск event loop(цикла событий)

