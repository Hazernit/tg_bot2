from Bot import dp, bot, session, dbContext
from Bot import get_dialog_profile_panel
from Bot.Entities import *
from aiogram import types

@dp.message_handler(lambda message: message.text == "Мой профиль")
async def my_profile(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    reply_markup = None
    if user.type == "executor":
        text = "Вы в профиле багета(исполнителя):\n"
        stats = user.executor.stats

        text += f"Рейтинг: {stats.rating}\n"
        text += f"Выполненных заказов: {stats.numСompletedOrders}\n"
        text += f"Ваш счёт: {user.wallet.balance} RUB\n"
        text += f"Ваши отзывы:\n"
        await bot.send_message(user.tgid, text, reply_markup=get_dialog_profile_panel()) 
    elif user.type == "customer":
        text = "Вы в профиле багета(заказчика):\n"
        stats = user.customer.stats

        text += f"Рейтинг: {stats.rating}\n"
        text += f"Завершенных заказов: {stats.numСompletedOrders}\n"
        text += f"Ваш счёт: {user.wallet.balance} RUB\n"
        text += f"Ваши отзывы:\n"
        await bot.send_message(user.tgid, text, reply_markup=get_dialog_profile_panel()) 

    session.update(user.tgid)