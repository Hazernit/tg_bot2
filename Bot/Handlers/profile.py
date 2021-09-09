from Bot.Handlers.selector import Selector
from sqlalchemy.sql.operators import isnot
from Bot.telegram import dp, bot
from Bot.database import create_new_session
from Bot import get_dialog_profile_panel
from Bot.Entities import *
from aiogram import types
from constants import CRITERIA, ROLES
from sqlalchemy import func, text, and_

@dp.message_handler(lambda message: message.text == "Мой профиль")
async def my_profile(message: types.Message):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=message.from_user.id).first()

        if not user or not (user.customer or user.executor):
            await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        if user.executor and user.type == "executor":
            stats = user.executor.stats
            resultText = "Вы в профиле багета(исполнителя):\n"
        elif user.customer and user.type == "customer":
            stats = user.customer.stats
            resultText = "Вы в профиле багета(заказчика):\n"
        else:
            await bot.send_message(user.tgid, "Вы не вошли не в один из аккаунтов")
            return

        resultText += f"Рейтинг: {stats.rating}\n"
        resultText += f"Выполненных заказов: {stats.numСompletedOrders}\n"
        resultText += f"Ваш счёт: {user.wallet.balance} RUB\n"
        resultText += f"Ваши три основных критерия:\n"
        crits = session.query(
            Assessment.user_id, 
            Assessment.account_type,
            Criteria.criteria_id, 
            func.count(Criteria.criteria_id).label('total')
            ).join(
                Criteria, Criteria.assessment_id == Assessment.id
            ).filter(
                and_(
                    Assessment.user_id == user.id,
                    Assessment.account_type == user.type
                )
            ).group_by(
                Criteria.criteria_id
            ).order_by(
                text('total DESC')
        ).limit(3).all()

        for crit in crits:
            resultText += f" - {CRITERIA[crit[2]]} {crit[3]}x\n"

        resultText += f"Ваши отзывы:\n"

        showEditTags = False
        if user.executor and not user.executor.wait_confirm:
            showEditTags = True

        await bot.send_message(user.tgid, resultText, reply_markup=get_dialog_profile_panel(
            showEditTags,
            registerExecutor = user.executor == None,
            registerCustomer = user.customer == None
        )) 




@dp.callback_query_handler(lambda c: c.data == "startChangeTags")
async def start_change_tags(callback_query: types.CallbackQuery):
    selector = Selector(callback_query.id, ROLES, change_tags, lambda x: ROLES[x], support=True, selector_message="Выберите направление: ")
    await selector.start_selector()

async def change_tags(user_tgid, specializations):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=user_tgid).first()
            
        if not user:
            await bot.send_message(user.tgid, "Вы не зарегестрированы. \nПропишите /start")

        data = user.executor.specializations
        with create_new_session() as session:
            for i in data:
                session.delete(i)

            for specialtyId in specializations:
                specialization = Specialization()
                specialization.executor = user.executor
                specialization.specializationId = specialtyId

            session.commit()

        user.executor.wait_confirm = True

        await bot.send_message(user.tgid, "Ваши направления(теги) изменены. Ваш аккаунт ожидает подтверждения")



@dp.callback_query_handler(lambda c: c.data == "showAssessments")
async def start_change_tags(callback_query: types.CallbackQuery):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=callback_query.from_user.id).first()

        if not user:
            await bot.send_message(user.tgid, "Вы не зарегестрированы. \nПропишите /start")
        
        for assessment in user.assessments:
            if assessment.account_type == user.type:
                result = f"Рейнтинг: {assessment.rating}\n"
                result += f"Критерии: \n"
                for crit in assessment.criteria:
                    result += f" - {CRITERIA[crit.criteria_id]}\n"

                result += f"Комментарий: {assessment.comment}\n"

                await bot.send_message(user.tgid, result)