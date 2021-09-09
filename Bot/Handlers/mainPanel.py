from aiogram.types import ParseMode

from Bot.telegram import dp, bot
from Bot.database import create_new_session
from Bot import get_customer_panel, get_executor_panel
from Bot.Entities import *
from aiogram import types

@dp.message_handler(lambda message: message.text == "Сменить профиль")
async def change_profile(message: types.Message):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=message.from_user.id).first()

        if not user or not (user.customer or user.executor):
            await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        reply_markup = None
        if user.type == "executor":
            if not user.customer:
                await bot.send_message(user.tgid, "Вы не зарегестрированы как Заказчик. Зайдите в 'Мой профиль' для регистрации.")
                return
            user.type = "customer"
            session.commit()
            reply_markup = get_customer_panel()
            await bot.send_message(user.tgid, "Вы теперь в профиле Заказчика", reply_markup=reply_markup) 
        elif user.type == "customer":
            if not user.executor:
                await bot.send_message(user.tgid, "Вы не зарегестрированы как Исполнитель. Зайдите в *«Мой профиль»* для регистрации.",parse_mode=ParseMode.MARKDOWN)
                return
                
            if user.executor.wait_confirm:
                await bot.send_message(user.tgid, "Ожидайте. Ваш аккаунт на рассмотрении\n"
                                                  "Если есть вопросы свяжитесь с администраторм выбрав в меню *«Поддержка»*",parse_mode=ParseMode.MARKDOWN)
                return

            user.type = "executor"
            session.commit()
            reply_markup = get_executor_panel()
            await bot.send_message(user.tgid, "Вы теперь в профиле Исполнителя", reply_markup=reply_markup) 
        else: 
            await bot.send_message(user.tgid, "Вы не вошли не в один из аккаунтов. Для входа впишите, либо нажмите /start")


