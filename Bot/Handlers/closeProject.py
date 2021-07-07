from Bot import dp, bot, session, dbContext
from Bot.Entities import *
from aiogram import types
from constants import STATES

@dp.callback_query_handler(lambda c: c.data.startswith("closeProject"))
async def closeProject(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    projectId = int(callback_query.data.split()[1])

    order = dbContext.query(Order).filter_by(id=projectId).first()

    if not order:
        await bot.send_message(user.tgid, "Проект не найден")

    if order.state == STATES["WORKED"]:
        order.state = STATES["COMPLETED"]

        await bot.send_message(order.customer.tgid, "Проект завершен, деньги будут переведены исполнителю")
        await bot.send_message(order.executor.tgid, f"Уведомление\n{order.title}\n\nПроект завершен, деньги будут переведены на Ваш счёт")

        order.executor.user.wallet.balance = order.executor.user.wallet.balance + order.budget
        dbContext.commit()
