from Bot import dp, bot, session, dbContext
from Bot import get_dialog_panel, get_customer_panel, get_executor_panel
from Bot.Entities import *
from aiogram import types
from constants import STATES


@dp.message_handler(lambda message: message.text == "Проекты")
async def projects(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    if user.type == "executor":
        orders = user.executor.orders
    elif user.type == "customer":
        orders = user.customer.orders

    orders = list(filter(lambda x: x.state != STATES["BLOCKED"] and x.state != STATES["CANCELED"] and x.state != STATES["COMPLETED"], orders))

    if len(orders) == 0:
        await bot.send_message(user.tgid, "Активных проектов на данный момент нету")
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
            reply_markup = get_dialog_panel(order.id, 
                                            interlocutor.tgid if interlocutor else None, 
                                            confirmationPay=order.state == STATES["FOUND"],
                                            closeProject=order.state == STATES["WORKED"],
                                            cancelProject=order.state == STATES["SEARCH_EXECUTOR"] or order.state == STATES["FOUND"])
        else:
            reply_markup = get_dialog_panel(order.id, interlocutor.tgid)

        if len(order.attachments) > 1:
            media = types.MediaGroup()

            for attachment in order.attachments:
                if attachment.type == "photo":
                    media.attach_photo(attachment.path)
                elif attachment.type == "document":
                    media.attach_document(attachment.path)

            await bot.send_media_group(user.tgid, media)
            await bot.send_message(user.tgid, text, reply_markup=reply_markup)
        elif len(order.attachments) == 1:
            if order.attachments[0].type == "photo":
                await bot.send_photo(user.tgid, order.attachments[0].path, caption=text, reply_markup=reply_markup)
            elif order.attachments[0].type == "document":
                await bot.send_document(user.tgid, order.attachments[0].path, caption=text, reply_markup=reply_markup)
        else:
            await bot.send_message(user.tgid, text, reply_markup=reply_markup)