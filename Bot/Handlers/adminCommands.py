from Bot import dp, bot, session, dbContext
from Bot import get_dialog_admin_withdraw_panel
from Bot.Entities import *
from aiogram import types
from constants import ADMIN_ROLES

@dp.message_handler(commands=['withdraws'])
async def withdraws(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    if user.role.rank != ADMIN_ROLES["Главный администратор"]:
        await bot.send_message(message.from_user.id, "Вы не имеете достаточно прав")
        return

    withdraws = dbContext.query(Withdraw).filter_by(closed=False).all()

    for withdraw in withdraws:
        text = f"ID: {withdraw.id}\n"
        text += f"Реквизиты: {withdraw.requisites}\n"
        text += f"Сумма: {withdraw.sum}\n"
        
        await bot.send_message(user.tgid, text, reply_markup=get_dialog_admin_withdraw_panel(withdraw.id))

@dp.callback_query_handler(lambda c: c.data.startswith("cancelWithdraw"))
async def payment(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    if user.role.rank != ADMIN_ROLES["Главный администратор"]:
        await bot.send_message(message.from_user.id, "Вы не имеете достаточно прав")
        return

    withdrawId = int(callback_query.data.split()[1])

    withdraw = dbContext.query(Withdraw).filter_by(id=withdrawId).first()

    withdraw.closed = True

    withdraw.user.wallet.balance = withdraw.user.wallet.balance + withdraw.sum

    dbContext.commit()

    await bot.send_message(user.tgid, "Операция отменена")
    await bot.send_message(withdraw.user.tgid, "Вывод денег был отменён администратором. Ваши деньги были возращены на Ваш счёт")



@dp.callback_query_handler(lambda c: c.data.startswith("applyWithdraw"))
async def payment(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    if user.role.rank != ADMIN_ROLES["Главный администратор"]:
        await bot.send_message(message.from_user.id, "Вы не имеете достаточно прав")
        return

    withdrawId = int(callback_query.data.split()[1])

    withdraw = dbContext.query(Withdraw).filter_by(id=withdrawId).first()

    withdraw.closed = True

    dbContext.commit()

    await bot.send_message(user.tgid, "Завершено")
    await bot.send_message(withdraw.user.tgid, "Вам вывели деньги по вашим реквизитам")