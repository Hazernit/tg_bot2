from Bot import dp, bot, session, dbContext
from Bot import get_dialog_panel, get_specialty_panel, get_customer_panel, get_executor_panel
from Bot.Entities import *
from Bot import SearchOrderState
from aiogram import types
from aiogram.dispatcher import FSMContext
from constants import STATES


@dp.message_handler(lambda message: message.text == "Поиск заказов")
async def search_project(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    await bot.send_message(user.tgid, "Введите минимальную сумму багета")

    await SearchOrderState.MinBudget.set()

@dp.message_handler(lambda message: not message.text.isdigit(), state=SearchOrderState.MinBudget)
async def invalid(message: types.Message, state: FSMContext):
    await message.reply("Вы должны ввести число без плавающей запятой")

@dp.message_handler(lambda message: message.text.isdigit(), state=SearchOrderState.MinBudget)
async def enter_min_badget(message: types.Message, state: FSMContext):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    orders = dbContext.query(Order).filter(Order.budget >= int(message.text), Order.state == STATES["SEARCH_EXECUTOR"]).all()

    if len(orders) == 0:
        await bot.send_message(user.tgid, "Активных проектов на данный момент нету")

    for order in orders:
        text = f"Проект под номером: {order.id}\n"
        text += f"Название: {order.title}\n"
        text += f"Описание: {order.description}\n"
        text += f"Багет: {order.budget}\n"
        text += "\n"

        if len(order.attachments) > 1:
            media = types.MediaGroup()

            for attachment in order.attachments:
                if attachment.type == "photo":
                    media.attach_photo(attachment.path)
                elif attachment.type == "document":
                    media.attach_document(attachment.path)

            await bot.send_media_group(user.tgid, media)
            await bot.send_message(user.tgid, text, reply_markup=get_dialog_panel(order.id, order.customer.tgid))
        elif len(order.attachments) == 1:
            if order.attachments[0].type == "photo":
                await bot.send_photo(user.tgid, order.attachments[0].path, caption=text, reply_markup=get_dialog_panel(order.id, order.customer.tgid))
            elif order.attachments[0].type == "document":
                await bot.send_document(user.tgid, order.attachments[0].path, caption=text, reply_markup=get_dialog_panel(order.id, order.customer.tgid))
        else:
            await bot.send_message(user.tgid, text, reply_markup=get_dialog_panel(order.id, order.customer.tgid))


    await state.finish()