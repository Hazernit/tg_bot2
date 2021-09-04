from sqlalchemy.sql.expression import or_
from Bot.telegram import dp, bot, session
from Bot.database import dbContext
from Bot import get_dialog_admin_withdraw_panel, get_admin_manage_project, get_admin_access_project, get_admin_access_executor, get_support_button
from Bot import send_order_message
from Bot.Entities import *
from aiogram import types
from constants import ADMIN_ROLES, STATES, ROLES
from sqlalchemy import or_

@dp.message_handler(commands=['withdraws'])
async def withdraws(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank != ADMIN_ROLES["Главный администратор"]:
        await bot.send_message(message.from_user.id, "Вы не имеете достаточно прав")
        return

    withdraws = dbContext.query(Withdraw).filter_by(closed=False).all()

    if len(withdraws) == 0:
        await bot.send_message(user.tgid, "Новых выводов нету")

    for withdraw in withdraws:
        tguser = await bot.get_chat(withdraw.user.tgid)

        text = f"ID: {withdraw.id}\n"
        text += f"Реквизиты: {withdraw.requisites}\n"
        text += f"Сумма: {withdraw.sum}\n"
        text += f'Никнейм: {tguser.username}\n'
        text += f'URL: {tguser.mention}\n'
        
        await bot.send_message(user.tgid, text, reply_markup=get_dialog_admin_withdraw_panel(withdraw.id, userTgid=withdraw.user.tgid))

@dp.callback_query_handler(lambda c: c.data.startswith("cancelWithdraw"))
async def payment(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank != ADMIN_ROLES["Главный администратор"]:
        await bot.send_message(callback_query.from_user.id, "Вы не имеете достаточно прав")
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
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank != ADMIN_ROLES["Главный администратор"]:
        await bot.send_message(callback_query.from_user.id, "Вы не имеете достаточно прав")
        return

    withdrawId = int(callback_query.data.split()[1])

    withdraw = dbContext.query(Withdraw).filter_by(id=withdrawId).first()

    withdraw.closed = True

    dbContext.commit()

    await bot.send_message(user.tgid, "Завершено")
    await bot.send_message(withdraw.user.tgid, "Вам вывели деньги по вашим реквизитам")


















@dp.message_handler(commands=['projects'])
async def projects(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank < ADMIN_ROLES["Модератор"]:
        await bot.send_message(message.from_user.id, "Вы не имеете достаточно прав")
        return

    orders = dbContext.query(Order).filter(
        or_(
            Order.state == STATES["SEARCH_EXECUTOR"], 
            Order.state == STATES["FOUND"], 
            Order.state == STATES["WORKED"]
        )
    ).all()

    if len(orders) == 0:
        await bot.send_message(user.tgid, "Проекты отсутствуют")

    for order in orders:
        text = f"ID: {order.id}\n"
        text += f"TGID заказчика: {order.customer.tgid}\n"

        executorTGID = order.executor.tgid if order.executor else "Отсутствует"
        text += f"TGID исполнителя: {executorTGID}\n"

        text += f"Название проекта: {order.title}\n" 
        text += f"Описание проекта: {order.description}\n" 
        text += f"Бюджет: {order.budget}\n" 
        text += f"Специализация: {order.specialization}\n"

        executorTgid = order.executor.tgid if order.executor else None

        await send_order_message(
            user.tgid, 
            order, 
            text, 
            reply_markup=get_admin_manage_project(
                order.id, 
                close=order.state == STATES["WORKED"],
                customerTgid=order.customer.tgid,
                executorTgid=executorTgid
            )
        )

@dp.callback_query_handler(lambda c: c.data.startswith("аdminCloseProject"))
async def cancel_project(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank < ADMIN_ROLES["Модератор"]:
        await bot.send_message(callback_query.from_user.id, "Вы не имеете достаточно прав")
        return

    orderId = int(callback_query.data.split()[1])

    order = dbContext.query(Order).filter_by(id=orderId).first()

    if order.state == STATES["WORKED"]:
        order.executor.user.wallet.balance = order.executor.user.wallet.balance + order.budget
    
    order.state = STATES["COMPLETED"]
    dbContext.commit()

    await bot.send_message(user.tgid, "Проект завершен")

    customerText = "Ваш проект был завершен администратором. \n"
    customerText += f"ID вашего проекта: {order.id}\n"
    customerText += f"Название вашего проекта: {order.title}\n"

    await bot.send_message(order.customer.tgid, customerText, reply_markup=get_support_button())

    executorText = "Ваш проект был завершен администратором. Деньги переведены на Ваш счёт\n"
    executorText += f"ID вашего проекта: {order.id}\n"
    executorText += f"Название вашего проекта: {order.title}\n"

    await bot.send_message(order.executor.tgid, executorText, reply_markup=get_support_button())

@dp.callback_query_handler(lambda c: c.data.startswith("аdminСancelProject"))
async def cancel_project(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank < ADMIN_ROLES["Модератор"]:
        await bot.send_message(callback_query.from_user.id, "Вы не имеете достаточно прав")
        return

    orderId = int(callback_query.data.split()[1])

    order = dbContext.query(Order).filter_by(id=orderId).first()

    if order.state == STATES["WORKED"]:
        order.customer.user.wallet.balance = order.customer.user.wallet.balance + order.budget
    
    

    await bot.send_message(user.tgid, "Проект заблокирован")

    if order.state == STATES["WORKED"]:
        customerText = "Ваш проект был отменён администратором. \nДеньги вернулись на Ваш баланс\n"
        order.state = STATES["CANCELED"]
    else:
        customerText = "Ваш проект был заблокирован администратором. \n"
        order.state = STATES["BLOCKED"]

    customerText += f"ID вашего проекта: {order.id}\n"
    customerText += f"Название вашего проекта: {order.title}\n"

    await bot.send_message(order.customer.tgid, customerText, reply_markup=get_support_button())

    executorText = "Ваш проект был отменён администратором.\n"
    executorText += f"ID вашего проекта: {order.id}\n"
    executorText += f"Название вашего проекта: {order.title}\n"
    await bot.send_message(order.customer.tgid, executorText, reply_markup=get_support_button())

    dbContext.commit()

















@dp.message_handler(commands=['newprojects'])
async def newprojects(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank < ADMIN_ROLES["Модератор"]:
        await bot.send_message(message.from_user.id, "Вы не имеете достаточно прав")
        return


    orders = dbContext.query(Order).filter(Order.state == STATES["WAIT"]).all()

    if len(orders) == 0:
        await bot.send_message(user.tgid, "Новые проекты отсутствуют")

    for order in orders:
        text = f"ID: {order.id}\n"
        text += f"TGID заказчика: {order.customer.tgid}\n"

        executorTGID = order.executor.tgid if order.executor else "Отсутствует"
        text += f"TGID исполнителя: {executorTGID}\n"

        text += f"Название проекта: {order.title}\n" 
        text += f"Описание проекта: {order.description}\n" 
        text += f"Бюджет: {order.budget}\n" 
        text += f"Специализация: {order.specialization}\n"

        await send_order_message(user.tgid, order, text, reply_markup=get_admin_access_project(order.id, customerTgid=order.customer.tgid))

@dp.callback_query_handler(lambda c: c.data.startswith("аdminAccessProject"))
async def access_project(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank < ADMIN_ROLES["Модератор"]:
        await bot.send_message(callback_query.from_user.id, "Вы не имеете достаточно прав")
        return

    orderId = int(callback_query.data.split()[1])

    order = dbContext.query(Order).filter_by(id=orderId).first()

    order.state = STATES["SEARCH_EXECUTOR"]

    dbContext.commit()

    await bot.send_message(user.tgid, "Проект одобрен")

    customerText = "Ваш проект одобрен администрацией \n"
    customerText += f"ID вашего проекта: {order.id}\n"
    customerText += f"Название вашего проекта: {order.title}\n"

    await bot.send_message(order.customer.tgid, customerText)















@dp.message_handler(commands=['newexecutors'])
async def newexecutors(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank < ADMIN_ROLES["Администратор"]:
        await bot.send_message(message.from_user.id, "Вы не имеете достаточно прав")
        return


    executors = dbContext.query(Executor).filter_by(wait_confirm = True).all()

    if len(executors) == 0:
        await bot.send_message(user.tgid, "Новые аккаунты отсутствуют")

    for executor in executors:
        tguser = await bot.get_chat(executor.tgid)

        text = f"ID: {executor.id}\n"
        text += f"TGID: {executor.tgid}\n"
        
        text += f'Никнейм: {tguser.username}\n'
        text += f'Тег: {tguser.mention}\n'
        text += f'URL: {tguser.user_url}\n'
        text += f'Специальности: \n'

        for spec in executor.specializations:
            text += f' - {ROLES[spec.specializationId]}\n'

        await bot.send_message(user.tgid, text, reply_markup=get_admin_access_executor(executor.id, userId=executor.user.tgid))

@dp.callback_query_handler(lambda c: c.data.startswith("аdminAccessExecutor"))
async def access_executor(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank < ADMIN_ROLES["Модератор"]:
        await bot.send_message(callback_query.from_user.id, "Вы не имеете достаточно прав")
        return

    executorId = int(callback_query.data.split()[1])

    executor = dbContext.query(Executor).filter_by(id=executorId).first()

    executor.wait_confirm = False
    executor.initial_confirm = True

    dbContext.commit()

    await bot.send_message(user.tgid, "Аккаунт одобрен")

    text = "Ваш аккаунт одобрен администрацией\n"
    if executor.user.type == None:
        text += "Войдите в аккаунт введя /start"
    await bot.send_message(executor.tgid, text)

@dp.callback_query_handler(lambda c: c.data.startswith("аdminСancelExecutor"))
async def cancel_executor(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.role.rank < ADMIN_ROLES["Модератор"]:
        await bot.send_message(callback_query.from_user.id, "Вы не имеете достаточно прав")
        return

    executorId = int(callback_query.data.split()[1])

    executor = dbContext.query(Executor).filter_by(id = executorId).first()

    if not executor.initial_confirm:
        dbContext.delete(executor)
    else:
        for spec in executor.specializations:
            dbContext.delete(spec)
    dbContext.commit()

    await bot.send_message(user.tgid, "Аккаунт не был одобрен")
    await bot.send_message(executor.tgid, "Ваш аккаунт не был одобрен администрацией")
