from Bot import dp, bot, session, dbContext, get_info_invoice
from Bot.Entities import *
from aiogram import types
from constants import STATES

@dp.callback_query_handler(lambda c: c.data.startswith("confirmationPay"))
async def payment(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    projectId = int(callback_query.data.split()[1])

    order = dbContext.query(Order).filter_by(id=projectId).first()

    if not order:
        await bot.send_message(user.tgid, "Проект не найден")

    if order.state == STATES["FOUND"]:
        info = get_info_invoice(order.billId)
        status = info["status"]["value"]

        if status == "PAID":
            order.state = STATES["WORKED"]
            dbContext.commit()
            await bot.send_message(order.executor.tgid, f"Уведомление:\n{order.title}\n\nЗаказчик оплатил проект, вы можете начать работать")
            await bot.send_message(order.customer.tgid, "Оплата прошла успешно, исполнитель начнёт работать")
        elif status == "WAITING":
            await bot.send_message(order.customer.tgid, "Счет не был оплачен")
        elif status == "EXPIRED":
            await bot.send_message(order.customer.tgid, "Время жизни счета истекло. Счет не оплачен")
        elif status == "REJECTED":
            await bot.send_message(order.customer.tgid, "Счёт был отменён")

        

    
    