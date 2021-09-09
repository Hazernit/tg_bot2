from aiogram.types import reply_keyboard, ParseMode
from Bot.telegram import dp, bot
from Bot.database import create_new_session
from Bot import get_support_button, get_cancel_payment_button
from Bot.Entities import *
from Bot import WithdrawState
from aiogram import types
from aiogram.dispatcher import FSMContext
from constants import STATES

@dp.callback_query_handler(lambda c: c.data.startswith("openWithdrawOfMoney"))
async def openWithdrawOfMoney(callback_query: types.CallbackQuery):
    text = "Введите реквизиты для вывода\n"
    text += "Желательно номер телефона привязанный к QIWI кошельку или QIWI кошелёк \nИначе взимается комиссия"

    await bot.send_message(callback_query.from_user.id, text, reply_markup=get_cancel_payment_button())

    await WithdrawState.next()

@dp.message_handler(state=WithdrawState.Requisites)
async def enterRequisites(message: types.Message, state: FSMContext):
    await state.update_data(requisites=message.text)

    await bot.send_message(message.from_user.id, "Введите сумму которую вы хотите вывести", reply_markup=get_cancel_payment_button())

    await WithdrawState.next()

@dp.message_handler(lambda message: not message.text.isdigit(), state=WithdrawState.Sum)
async def invalid(message: types.Message, state: FSMContext):
    await message.reply("Вы должны ввести число без плавающей запятой и доп. символов"
                        "*Пример: 300*", reply_markup=get_cancel_payment_button(True), parse_mode=ParseMode.MARKDOWN)


@dp.message_handler(lambda message: message.text.isdigit(), state=WithdrawState.Sum)
async def enter_pay(message: types.Message, state: FSMContext):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=message.from_user.id).first()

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

            session.add(withdraw)
            session.commit()

            await bot.send_message(user.tgid, "Деньги поставлены в очередь на вывод. Ожидайте.", reply_markup=get_support_button())

            await state.finish()
        else:
            if user.wallet.balance == 0:
                await bot.send_message(user.tgid, "У Вас пустой баланс")
                await state.finish()
                return

            await bot.send_message(user.tgid, "У Вас нет столько денег, введите корректное число", reply_markup=get_cancel_payment_button(True))

            

@dp.callback_query_handler(lambda c: c.data.startswith("cancelPayment"), state=WithdrawState)
async def cancel_payment(callback_query: types.CallbackQuery, state: FSMContext):
    await bot.answer_callback_query(callback_query.id)
    
    await state.finish()

    await bot.send_message(callback_query.from_user.id, "Вывод отменен")
    