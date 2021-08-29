from Bot import dp, bot, session, dbContext
from Bot import get_start_panel, get_specialty_panel, get_customer_panel, get_executor_panel
from Bot.Entities import *
from constants import ROLES
from aiogram import types

localSpecialityStorage = {}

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

@dp.message_handler(commands=['start', 'help'])
async def send_welcome(message: types.Message):
    reply_markup = None

    if(dbContext.query(User).filter(User.tgid == message.from_user.id).first() == None):
        registerUser(message.from_user.id)

        reply_markup = get_start_panel()
    else:
        user = session.get(message.from_user.id)
        if user.type == "customer":
            reply_markup = get_customer_panel()
        elif user.type == "executor":
            reply_markup = get_executor_panel()

    await message.answer(f'Здравствуйте, {message.from_user.full_name}!\n'
                         f'Задача этого сервиса -  помогать студентам и школьникам в учебе.\n'
                         f'Выполнение контрольных, задач, курсовых, рефератов и других заданий.\n'
                         f'Задания будут выполнять живые люди, а это значит, '
                         f'что преподаватель не сможет обвинить вас в списывании из интернета.\n'
                         f'Так же вы сможете самостоятельно выбирать себе помощника и договариваться с ним о стоимости работы.\n'
                         f'Или же стать помощником для кого-либо.\n'
                         f'Учитесь и зарабатывайте вместе с нами!', reply_markup=reply_markup)

@dp.callback_query_handler(lambda c: c.data == 'executor')
async def executor_handler(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return
        
    await bot.answer_callback_query(callback_query.id)
    await bot.send_message(callback_query.from_user.id, "Выберите направление: ", reply_markup=get_specialty_panel())

@dp.callback_query_handler(lambda c: c.data == 'customer')
async def customer_handler(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return
    customerStats = CustomerStatistic(rating = 10, numСompletedOrders=0)

    customer = Customer(tgid = user.tgid, stats=customerStats)

    user.customer = customer
    user.type = "customer"

    dbContext.commit()

    session.update(user.tgid)

    await bot.send_message(user.tgid, "Вы успешно зарегестрированы", reply_markup=get_customer_panel())

@dp.callback_query_handler(lambda c: c.data.startswith("selectSpecialty"))
async def select_specialty(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    specialtyId = int(callback_query.data.split()[1])

    if user.tgid not in localSpecialityStorage:
        localSpecialityStorage[user.tgid] = []

    for spec in localSpecialityStorage[user.tgid]:
        if spec == specialtyId:
            localSpecialityStorage[user.tgid].remove(spec)
            await bot.send_message(user.tgid, f"Убрано {ROLES[specialtyId]}")
            return

    localSpecialityStorage[user.tgid].append(specialtyId)

    await bot.send_message(user.tgid, f"Добавлено {ROLES[specialtyId]}")

@dp.callback_query_handler(lambda c: c.data.startswith("applySpecialty"))
async def applySpecialty(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. Пропишите /start")

    executorStats = ExecutorStatistic(rating = 10, numСompletedOrders=0)

    executor = Executor(tgid = user.tgid, stats=executorStats, wait_confirm=True)

    user.executor = executor

    for specialtyId in localSpecialityStorage[user.tgid]:
        specialization = Specialization()
        specialization.executor = user.executor
        specialization.specializationName = ROLES[specialtyId]

    localSpecialityStorage.pop(user.tgid)

    dbContext.commit()

    await bot.send_message(user.tgid, "Вы были поставлены в очередь на регистрацию")
