from aiohttp import web
import json
from sqlalchemy.exc import IntegrityError

from models import AsyncSession, Announcement


@web.middleware
async def session_middleware(request: web.Request, handler):
    async with AsyncSession() as session:
        request.session = session
        result = await handler(request)
        return result


async def create_error(error_cls, error_massage: str | list | dict):
    '''Обработчик ошибок'''
    error = json.dump({"Ошибка": error_massage})
    return error_cls(
        text=error,
        content_type="application/json"
        )


async def get_announcement_by_id(session, announcement_id: int) -> Announcement:
    '''Получение объявления по ID'''
    announcement = session.get(Announcement, announcement_id)
    if announcement is None:
        raise create_error(error_cls=web.HTTPNotFound, error_massage="Объявление не найдено!") 
    return announcement 


async def add_announcement(session, announcement: Announcement) -> Announcement:
    '''Добавление, изменение объявления'''
    try:
        session.add(announcement)
        session.commit()
    except IntegrityError:
        session.rollback()
        raise create_error(error_cls=web.HTTPConflict, error_massage="Такое объявление уже существует!")
    

app = web.Application()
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


    async def get(self, announcement_id):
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


    async def patch(self, announcement_id):
        '''Обновление объявлений'''
        announcement = await self.get_announcement()
        json_data = await self.request.json()

        if "headline" in json_data:
            announcement.headlined = json_data["headline"]

        if "description" in json_data:
            announcement.description = json_data["description"]

        if "owner" in json_data:
            announcement.owner = json_data["owner"]
        
        await add_announcement(self.session, announcement)
        return web.json_response(announcement.id_json)


    async def delete(self, announcement_id):
        '''Удаление объявлений'''
        announcement = await self.get_announcement()
        await self.session.delete(announcement)
        return web.json_response({"Статус": "Объявление успешно удалено!"})


'''Маршрутизация'''   
app.add_routes([
    web.post("/announcements", AnnouncementView.as_view()),
    web.get(r"/start/{announcement_id:\d+}", AnnouncementView.as_view()),
    web.patch(r"/start/{announcement_id:\d+}", AnnouncementView.as_view()),
    web.delete(r"/start/{announcement_id:\d+}", AnnouncementView.as_view())
]) 


web.run_app(app, port=8080) # Запуск event loop(цикла событий)

