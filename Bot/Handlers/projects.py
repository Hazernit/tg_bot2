from aiogram.types import ParseMode

from Bot.telegram import dp, bot
from Bot.database import create_new_session
from Bot import get_project_panel, send_order_message
from Bot.Entities import *
from aiogram import types
from constants import STATES


@dp.message_handler(lambda message: message.text == "Активные заказы")
async def projects(message: types.Message):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=message.from_user.id).first()

        if not user:
            await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        if user.type == "executor":
            orders = user.executor.orders
        elif user.type == "customer":
            orders = user.customer.orders
        else:
            await bot.send_message(user.tgid, "Вы не вошли не в один из аккаунтов\n"
                                              "*Нажмите /start для регестрации*", parse_mode=ParseMode.MARKDOWN)
            return

        orders = list(filter(lambda x: x.state != STATES["BLOCKED"] and x.state != STATES["CANCELED"] and x.state != STATES["COMPLETED"], orders))

        if len(orders) == 0 and user.type == "executor":
            await bot.send_message(user.tgid, "Активных заказов на данный момент нет.\n", parse_mode=ParseMode.MARKDOWN)
            return
        elif len(orders) == 0 and user.type == "customer":
            await bot.send_message(user.tgid, "Активных заказов на данный момент нет.\n"
                                              "Для создания заказа, выбирите в меню *«Создать заказ»*",
                                   parse_mode=ParseMode.MARKDOWN)
            return

        for order in orders:
            text = f"Название: {order.title}\n"
            text += f"Статус: {order.state}\n"
            text += f"Описание: {order.description}\n"
            text += f"Стоимость: {order.budget}\n"

            if order.customer.tgid == user.tgid:
                interlocutor = order.executor
            else:
                interlocutor = order.customer

            if order.customer.tgid == user.tgid:
                reply_markup = get_project_panel(interlocutor.tgid if interlocutor else None, 
                                                projectId=order.id, 
                                                confirmationPay=order.state == STATES["FOUND"],
                                                closeProject=order.state == STATES["WORKED"],
                                                cancelProject=order.state != STATES["WORKED"])
            else:
                reply_markup = get_project_panel(interlocutor.tgid, projectId=order.id)

            await send_order_message(user.tgid, order, text, reply_markup=reply_markup)