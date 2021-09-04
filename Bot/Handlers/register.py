from aiogram.types import reply_keyboard
from aiogram.types.bot_command import BotCommand
from sqlalchemy.sql.functions import session_user
from Bot.telegram import dp, bot
from Bot.database import create_new_session
from Bot import get_start_panel, get_customer_panel, get_executor_panel, get_support_button, get_specialty_panel_for_change_tags
from Bot.Entities import *
from Bot.Handlers import Selector
from constants import ROLES
from aiogram import types
import logging

logger = logging.getLogger(__name__)

def registerUser(session, tgid):
    #customerStats = CustomerStatistic(rating = 10, numСompletedOrders=0)
    #executorStats = ExecutorStatistic(rating = 10, numСompletedOrders=0)

    #customer = Customer(tgid = tgid, stats=customerStats)
    #executor = Executor(tgid = tgid, stats=executorStats, wait_confirm=None)

    wallet = Wallet(balance=0)

    #user = User(tgid=tgid, type="customer", customer=customer, executor=executor, wallet=wallet)
    user = User(tgid=tgid, wallet=wallet)

    session.add(user)
    session.commit()

    return user

def get_main_markup(tgid):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=tgid).first()

        if user.type == "customer":
            reply_markup = get_customer_panel()
        elif user.type == "executor":
            reply_markup = get_executor_panel()
        else:
            if user.customer:
                user.type = "customer"
                reply_markup = get_customer_panel()
                session.commit()
            elif user.executor and not user.executor.wait_confirm:
                user.type = "executor"
                reply_markup = get_executor_panel()
                session.commit()
            else:
                reply_markup = get_start_panel()

        return reply_markup

@dp.message_handler(commands=['info'])
async def info(message: types.Message):
    await bot.send_message(message.from_user.id, "Инфо")

@dp.message_handler(commands=['start', 'help'])
async def send_welcome(message: types.Message):
    reply_markup = None
    with create_new_session() as session:
        user = session.query(User).filter(User.tgid == message.from_user.id).first()

        if(user == None):
            registerUser(session, message.from_user.id)

            chatInfo = await bot.get_chat(message.from_user.id)
            logger.info(f"Register new user: [{message.from_user.id}] {chatInfo.mention}")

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
                BotCommand('/info', 'Информация'), 
                BotCommand('/start', "Перезапуск")
            ])
        else:
            reply_markup = get_main_markup(message.from_user.id)

            await message.answer(f'Доброго времени суток, {message.from_user.full_name}!\n'
                                f'Вы уже зарегестрированы на нашем сервисе\n'
                                f'Можете выложить свой заказ или попробывать стать исполнителем.\n', reply_markup=reply_markup)

            await bot.send_message(message.from_user.id, "Инфо")

            await bot.set_my_commands([
                BotCommand('/info', 'Информация'), 
                BotCommand('/start', "Перезапуск")
            ])

@dp.callback_query_handler(lambda c: c.data == 'executor')
async def executor_handler(callback_query: types.CallbackQuery):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=callback_query.from_user.id).first()

        await bot.answer_callback_query(callback_query.id)

        if not user:
            await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        if user.executor:
            await bot.send_message(user.tgid, "Вы уже зарегестрированы как Исполнитель")
            return

        selector = Selector(user.tgid, ROLES, registerExecutor, lambda x: ROLES[x], selector_message="Выберите направление: ")
        await selector.start_selector()

@dp.callback_query_handler(lambda c: c.data == 'customer')
async def customer_handler(callback_query: types.CallbackQuery):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=callback_query.from_user.id).first()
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

        session.commit()

        chatInfo = await bot.get_chat(callback_query.from_user.id)
        logger.info(f"Register new customer: [{callback_query.id}] {chatInfo.mention}")

        await bot.send_message(user.tgid, "Вы успешно зарегестрированы", reply_markup=get_customer_panel())

async def registerExecutor(user_tgid, specializations, **kwargs):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=user_tgid).first()
            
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

        session.commit()

        chatInfo = await bot.get_chat(user.tgid)
        logger.info(f"The user sent an application to register an executor profile: [{user.tgid}] {chatInfo.mention}")

        await bot.send_message(user.tgid, "Вы были поставлены в очередь на регистрацию")

@dp.message_handler(lambda message: message.text == "Поддержка")
async def change_profile(message: types.Message):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=message.from_user.id).first()

        if not user:
            await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        await bot.send_message(user.tgid, "Вы можете обратиться в поддержку: ", reply_markup=get_support_button())
