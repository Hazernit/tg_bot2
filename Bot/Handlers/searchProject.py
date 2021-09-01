from Bot.telegram import dp, bot, session
from Bot.database import dbContext
from Bot import get_project_panel, send_order_message
from Bot.Entities import *
from Bot import SearchOrderState
from aiogram import types
from aiogram.dispatcher import FSMContext
from constants import STATES, ROLES


@dp.message_handler(lambda message: message.text == "Поиск заказов")
async def search_project(message: types.Message):
    user = session.get(message.from_user.id)

    if not user or not user.executor or user.type != "executor":
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.executor and user.executor.wait_confirm:
        await bot.send_message(message.from_user.id, "У Вас не подтвержденный аккаунт")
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
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    raw_orders = dbContext.query(Order).filter(Order.budget >= int(message.text), Order.state == STATES["SEARCH_EXECUTOR"]).all()

    orders = []
    for i in raw_orders:
        for j in user.executor.specializations:
            if i.specialization == ROLES[j.specializationId]:
                orders.append(i)
                break 

    if len(orders) == 0:
        await bot.send_message(user.tgid, "Активных проектов на данный момент нету")

    for order in orders:
        text = f"Проект под номером: {order.id}\n"
        text += f"Название: {order.title}\n"
        text += f"Описание: {order.description}\n"
        text += f"Багет: {order.budget}\n"
        text += "\n"

        await send_order_message(user.tgid, order, text, reply_markup=get_project_panel(order.customer.tgid, projectId=order.id))


    await state.finish()