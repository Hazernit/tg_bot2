from Bot.telegram import dp, bot
from Bot.database import create_new_session
from Bot.Entities import *
from aiogram import types
from constants import STATES

@dp.callback_query_handler(lambda c: c.data.startswith("cancelProject"))
async def closeProject(callback_query: types.CallbackQuery):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=callback_query.from_user.id).first()

        await bot.answer_callback_query(callback_query.id)

        projectId = int(callback_query.data.split()[1])

        order = session.query(Order).filter_by(id=projectId).first()

        if not order:
            await bot.send_message(user.tgid, "Проект не найден")

        order.state = STATES["CANCELED"]

        session.commit()

        await bot.send_message(order.customer.tgid, "Проект отменён")
        if order.executor != None:
            await bot.send_message(order.executor.tgid, f"Уведомление\n{order.title}\n\nПроект отменён")
