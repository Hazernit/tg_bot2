from Bot import dp, bot, session, dbContext, get_info_invoice
from Bot.Entities import *
from Bot import WithdrawState
from aiogram import types
from aiogram.dispatcher import FSMContext
from constants import STATES

@dp.callback_query_handler(lambda c: c.data.startswith("openWithdrawOfMoney"))
async def openWithdrawOfMoney(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    await bot.send_message(user.tgid, "Введите реквизиты для вывода")

    await WithdrawState.Requisites.set()

@dp.message_handler(state=WithdrawState.Requisites)
async def enterRequisites(message: types.Message, state: FSMContext):
    user = session.get(message.from_user.id)

    await state.update_data(requisites=message.text)

    await bot.send_message(user.tgid, "Введите сумму которую вы хотите вывести")

    await WithdrawState.next()

@dp.message_handler(lambda message: not message.text.isdigit(), state=WithdrawState.Sum)
async def invalid(message: types.Message, state: FSMContext):
    await message.reply("Вы должны ввести число без плавающей запятой")


@dp.message_handler(lambda message: message.text.isdigit(), state=WithdrawState.Sum)
async def enter_pay(message: types.Message, state: FSMContext):
    user = session.get(message.from_user.id)

    data = await state.get_data()
    requisites = data.get("requisites")
    sum = int(message.text)

    if user.wallet.balance >= sum:
        withdraw = Withdraw()

        withdraw.user = user 
        withdraw.requisites = requisites
        withdraw.sum = sum
        withdraw.closed = False

        user.wallet.balance = user.wallet.balance - sum

        dbContext.add(withdraw)
        dbContext.commit()

        await bot.send_message(user.tgid, "Деньги поставлены в очередь на вывод. Ожидайте.")

        await state.finish()
    else:
        await bot.send_message(user.tgid, "У Вас нету столько денег, введите корректное число")
