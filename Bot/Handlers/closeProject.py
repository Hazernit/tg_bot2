from os import stat
from Bot.telegram import dp, bot, session
from Bot.database import dbContext
from Bot import AssessmentState, get_dialog_rating, get_criteria_markup
from Bot.Entities import *
from aiogram import types
from aiogram.dispatcher import FSMContext
from constants import CRITERIA, STATES

@dp.callback_query_handler(lambda c: c.data.startswith("closeProject"))
async def closeProject(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    projectId = int(callback_query.data.split()[1])

    order = dbContext.query(Order).filter_by(id=projectId).first()
    
    if not order:
        await bot.send_message(user.tgid, "Проект не найден")

    if order.state == STATES["WORKED"]:
        order.state = STATES["COMPLETED"]

        await bot.send_message(order.customer.tgid, "Проект завершен, деньги будут переведены исполнителю")
        await bot.send_message(order.executor.tgid, f"Уведомление\n{order.title}\n\nПроект завершен, деньги будут переведены на Ваш счёт")

        await bot.send_message(order.customer.tgid, "Поставьте оценку исполнителю от 1 до 5", 
                                reply_markup=get_dialog_rating("executor", order.id))
        await bot.send_message(order.executor.tgid, "Поставьте оценку заказчику от 1 до 5",
                                reply_markup=get_dialog_rating("customer", order.id))

        await AssessmentState.Rating.set()

        executorState = dp.current_state(chat=order.executor.tgid, user=order.executor.tgid)
        await executorState.set_state(AssessmentState.Rating)

        order.executor.user.wallet.balance = order.executor.user.wallet.balance + order.budget
        dbContext.commit()

@dp.callback_query_handler(lambda c: c.data.startswith("closeRating"), state=AssessmentState.Rating)
async def close_rating(callback_query: types.CallbackQuery, state: FSMContext):
    user = session.get(callback_query.from_user.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    await bot.answer_callback_query(callback_query.id, text="Вы не оставили отзыв", show_alert=True)
    await state.finish()

@dp.callback_query_handler(lambda c: c.data.startswith("applyRating"), state=AssessmentState.Rating)
async def enter_rating(callback_query: types.CallbackQuery, state: FSMContext):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    type = callback_query.data.split()[1]
    idOrder = int(callback_query.data.split()[2])
    rating = int(callback_query.data.split()[3])
    
    await state.update_data(idOrder=idOrder, type=type, rating=rating)

    await bot.send_message(user.tgid, "Введите свой комментарий") 
    await AssessmentState.next()

@dp.message_handler(state=AssessmentState.Comment)
async def enter_comment(message: types.Message, state: FSMContext):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    await state.update_data(comment=message.text)

    await bot.send_message(user.tgid, "Выберите критерии: ", reply_markup=get_criteria_markup())

    await AssessmentState.next()

@dp.callback_query_handler(lambda c: c.data.startswith("selectCriteria"), state=AssessmentState.Criteria)
async def closeProject(callback_query: types.CallbackQuery, state: FSMContext):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    data = await state.get_data()
    criteria = data.get("criteria")

    if not criteria:
        criteria = []

    selected_critId = int(callback_query.data.split()[1])

    for critId in criteria:
        if critId == selected_critId:
            criteria.remove(critId)
            await state.update_data(criteria=criteria)
            await bot.send_message(user.tgid, f"Убрано {CRITERIA[selected_critId]}")
            return

    criteria.append(selected_critId)
    await state.update_data(criteria=criteria)

    await bot.send_message(user.tgid, f"Добавлено {CRITERIA[selected_critId]}")

@dp.callback_query_handler(lambda c: c.data.startswith("applyCriteria"), state=AssessmentState.Criteria)
async def closeProject(callback_query: types.CallbackQuery, state: FSMContext):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    data = await state.get_data()
    idOrder = data.get("idOrder")
    type = data.get("type")
    rating = data.get("rating")
    comment = data.get("comment")
    criteria = data.get("criteria")

    order = dbContext.query(Order).filter_by(id=idOrder).first()

    if order:
        assessment = Assessment()
        assessment.order = order

        assessment.rating = rating
        assessment.comment = comment

        for value in criteria:
            criter = Criteria()
            criter.criteria_id = value
            criter.assessment = assessment
        
        if type == "executor":
            assessment.user = order.executor.user
            assessment.account_type = "executor"

            order.executor.stats.rating = order.executor.stats.rating + rating
        else:
            assessment.user = order.customer.user
            assessment.account_type = "customer"

            order.customer.stats.rating = order.customer.stats.rating + rating

        dbContext.commit()
    
    await bot.send_photo(
        user.tgid, 
        photo=types.InputFile("resource/cp1.jpg"), 
        caption="Какой ты котик😋. Уффф!\n"
                "Спасибо за использование нашего сервиса🥰\n"
                "Обращайся снова😉"
    )
    if type == "executor":
        await bot.send_message(order.executor.tgid, "Заказчик оставил Вам отзыв!😋")
    elif type == "customer":
        await bot.send_message(order.customer.tgid, "Исполнитель оставил Вам отзыв!😋")

    await state.finish()
