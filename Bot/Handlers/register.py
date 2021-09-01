from aiogram.types import reply_keyboard
from aiogram.types.bot_command import BotCommand
from Bot.telegram import dp, bot, session
from Bot.database import dbContext
from Bot import get_start_panel, get_customer_panel, get_executor_panel, get_support_button, get_specialty_panel_for_change_tags
from Bot.Entities import *
from Bot.Handlers import Selector
from constants import ROLES
from aiogram import types

def registerUser(tgid):
    #customerStats = CustomerStatistic(rating = 10, numСompletedOrders=0)
    #executorStats = ExecutorStatistic(rating = 10, numСompletedOrders=0)

    #customer = Customer(tgid = tgid, stats=customerStats)
    #executor = Executor(tgid = tgid, stats=executorStats, wait_confirm=None)

    wallet = Wallet(balance=0)

    #user = User(tgid=tgid, type="customer", customer=customer, executor=executor, wallet=wallet)
    user = User(tgid=tgid, wallet=wallet)

    dbContext.add(user)
    dbContext.commit()

    return user

def get_main_markup(tgid):
    user = session.get(tgid)

    if user.type == "customer":
        reply_markup = get_customer_panel()
    elif user.type == "executor":
        reply_markup = get_executor_panel()
    else:
        if user.customer:
            user.type = "customer"
            reply_markup = get_customer_panel()
            dbContext.commit()
        elif user.executor and not user.executor.wait_confirm:
            user.type = "executor"
            reply_markup = get_executor_panel()
            dbContext.commit()
        else:
            reply_markup = get_start_panel()

    return reply_markup

@dp.message_handler(commands=['info'])
async def info(message: types.Message):
    await bot.send_message(message.from_user.id, "Инфо")

@dp.message_handler(commands=['start', 'help'])
async def send_welcome(message: types.Message):
    reply_markup = None

    if(dbContext.query(User).filter(User.tgid == message.from_user.id).first() == None):
        registerUser(message.from_user.id)

        reply_markup = get_start_panel()

        await message.answer(f'Здравствуйте, {message.from_user.full_name}!\n'
                         f'Задача этого сервиса -  помогать студентам и школьникам в учебе.\n'
                         f'Выполнение контрольных, задач, курсовых, рефератов и других заданий.\n'
                         f'Задания будут выполнять живые люди, а это значит, '
                         f'что преподаватель не сможет обвинить вас в списывании из интернета.\n'
                         f'Так же вы сможете самостоятельно выбирать себе помощника и договариваться с ним о стоимости работы.\n'
                         f'Или же стать помощником для кого-либо.\n'
                         f'Учитесь и зарабатывайте вместе с нами!', reply_markup=reply_markup)

        await bot.send_message(message.from_user.id, "Инфо")

        await bot.set_my_commands([
            BotCommand('/init', 'Информация')
        ])
    else:
        reply_markup = get_main_markup(message.from_user.id)

        await message.answer(f'Доброго времени суток, {message.from_user.full_name}!\n'
                             f'Вы уже зарегестрированы на нашем сервисе\n'
                             f'Можете выложить свой заказ или попробывать стать исполнителем.\n', reply_markup=reply_markup)

        await bot.send_message(message.from_user.id, "Инфо")

        await bot.set_my_commands([
            BotCommand('/info', 'Информация')
        ])

@dp.callback_query_handler(lambda c: c.data == 'executor')
async def executor_handler(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.executor:
        await bot.send_message(user.tgid, "Вы уже зарегестрированы как Исполнитель")
        return
        
    await bot.answer_callback_query(callback_query.id)

    selector = Selector(user, ROLES, registerExecutor, lambda x: ROLES[x], selector_message="Выберите направление: ")
    await selector.start_selector()

@dp.callback_query_handler(lambda c: c.data == 'customer')
async def customer_handler(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    if user.customer:
        await bot.send_message(user.tgid, "Вы уже зарегестрированы как Заказчик")
        return

    customerStats = CustomerStatistic(rating = 10, numСompletedOrders=0)

    customer = Customer(tgid = user.tgid, stats=customerStats)

    user.customer = customer
    user.type = "customer"

    dbContext.commit()

    session.update(user.tgid)

    await bot.send_message(user.tgid, "Вы успешно зарегестрированы", reply_markup=get_customer_panel())

async def registerExecutor(user, specializations, **kwargs):
    if not user:
        await bot.send_message(user.tgid, "Вы не зарегестрированы. \nПропишите /start")

    if user.executor:
        await bot.send_message(user.tgid, "Вы уже зарегестрированы как Исполнитель")
        return

    executorStats = ExecutorStatistic(rating = 10, numСompletedOrders=0)

    executor = Executor(tgid = user.tgid, stats=executorStats, wait_confirm=True, initial_confirm=False)

    user.executor = executor

    for specialtyId in specializations:
        specialization = Specialization()
        specialization.executor = user.executor
        specialization.specializationId = specialtyId

    dbContext.commit()

    await bot.send_message(user.tgid, "Вы были поставлены в очередь на регистрацию")

@dp.message_handler(lambda message: message.text == "Поддержка")
async def change_profile(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    await bot.send_message(user.tgid, "Вы можете обратиться в поддержку: ", reply_markup=get_support_button())
