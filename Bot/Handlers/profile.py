from sqlalchemy.sql.operators import isnot
from Bot import dp, bot, session, dbContext
from Bot import get_dialog_profile_panel, get_specialty_panel
from Bot.Entities import *
from aiogram import types
from constants import CRITERIA
from sqlalchemy import func, text, and_

@dp.message_handler(lambda message: message.text == "Мой профиль")
async def my_profile(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    if user.type == "executor":
        stats = user.executor.stats
        resultText = "Вы в профиле багета(исполнителя):\n"
    else:
        stats = user.customer.stats
        resultText = "Вы в профиле багета(заказчика):\n"

    resultText += f"Рейтинг: {stats.rating}\n"
    resultText += f"Выполненных заказов: {stats.numСompletedOrders}\n"
    resultText += f"Ваш счёт: {user.wallet.balance} RUB\n"
    resultText += f"Ваши три основных критерия:\n"
    crits = dbContext.query(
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

    for assessment in user.assessments:
        if assessment.account_type == user.type:
            result = f"Рейнтинг: {assessment.rating}\n"
            result += f"Комментарий: {assessment.comment}\n"
            result += f"Критерии: "
            for crit in assessment.criteria:
                result += f"{CRITERIA[crit.criteria_id]}, "

            result = result.rstrip(', ')
            await bot.send_message(user.tgid, result)

    session.update(user.tgid)
