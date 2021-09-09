from aiogram.types import ParseMode

from Bot.Handlers.selector import Selector
from Bot.telegram import dp, bot
from Bot.database import create_new_session
from Bot import get_specialty_panel_for_create_project, get_cancel_create_project
from Bot import CreateOrderState
from Bot.Entities import *
from aiogram import types
from aiogram.dispatcher import FSMContext
from constants import STATES, ROLES

filesLocalStorage = {}

@dp.message_handler(lambda message: message.text == "Создать заказ")
async def create_project(message: types.Message):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=message.from_user.id).first()

        if not user or not user.customer or user.type != "customer":
            await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        await bot.send_message(user.tgid, "Введите название заказа: ", reply_markup=get_cancel_create_project())

        await CreateOrderState.Title.set()

@dp.message_handler(state=CreateOrderState.Title)
@dp.message_handler(lambda message: not message.text.startswith("selectCreateSpecialty"), state=CreateOrderState.Specialization)
async def enter_title(message: types.Message, state: FSMContext):
    await state.update_data(title=message.text)
        
    selector = Selector(message.from_user.id, ROLES, enter_specialization, lambda x: ROLES[x], selector_message="Выберите одно направление: ", multiple=False, state=state)
    await selector.start_selector()
    await CreateOrderState.Specialization.set()

async def enter_specialization(user_tgid, specialtyId, state=None):
    if not state:
        return

    await state.update_data(specialization=ROLES[specialtyId])

    await bot.send_message(user_tgid, "Введите описание заказа: ", reply_markup=get_cancel_create_project())

    await CreateOrderState.next()

@dp.message_handler(state=CreateOrderState.Description)
async def enter_description(message: types.Message, state: FSMContext):
    await state.update_data(description=message.text)

    await bot.send_message(message.from_user.id, "Прикрепите фото или документ с заданием которое надо выполнить или пришлите любое сообщение что бы пропустить этот шаг", reply_markup=get_cancel_create_project())

    await CreateOrderState.next()

@dp.message_handler(state=CreateOrderState.Files, content_types=['document', 'photo', 'text'])
async def enter_file(message: types.Message, state: FSMContext):
    if message.text != None:
        await bot.send_message(message.from_user.id, "Введите стоимость заказа(только число)\n"
                                                     "*Пример: 300*", reply_markup=get_cancel_create_project(), parse_mode=ParseMode.MARKDOWN)
        await CreateOrderState.next()
        return
    elif message.document != None:
        fileData = message.document.file_id
        typeData = "document"
    elif len(message.photo) > 0:
        fileData = message.photo[-1].file_id
        typeData = "photo"
    else:
        fileData = None
        typeData = None

    if message.media_group_id != None:
        if message.from_user.id not in filesLocalStorage:
            filesLocalStorage[message.from_user.id] = [fileData]

            await bot.send_message(message.from_user.id, "Введите стоимость заказа")
            await state.update_data(files=filesLocalStorage[message.from_user.id], typeData=typeData)
            await CreateOrderState.next()
        else:
            filesLocalStorage[message.from_user.id].append(fileData)

            await state.update_data(files=filesLocalStorage[message.from_user.id], typeData=typeData)
    else:
        await bot.send_message(message.from_user.id, "Введите стоимость заказа")
        await state.update_data(files=[fileData], typeData=typeData)
        await CreateOrderState.next()

@dp.message_handler(lambda message: not message.text.isdigit(), state=CreateOrderState.Budget)
async def invalid(message: types.Message, state: FSMContext):
    await message.reply("Введите число без дополнительных символов, ТОЛЬКО ЦИФРЫ\n"
                        "*Пример: 300*", reply_markup=get_cancel_create_project(), parse_mode=ParseMode.MARKDOWN)


@dp.message_handler(lambda message: message.text.isdigit(), state=CreateOrderState.Budget)
async def enter_pay(message: types.Message, state: FSMContext):
    data = await state.get_data()
    title = data.get("title")
    description = data.get("description")
    files = data.get("files")
    typeData = data.get("typeData")
    specialization = data.get("specialization")
    budget = int(message.text)

    await state.finish()

    if message.from_user.id in filesLocalStorage:
        filesLocalStorage.pop(message.from_user.id)

    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=message.from_user.id).first()

        order = Order(customer=user.customer, title=title, description=description, budget=budget, state=STATES["WAIT"], specialization=specialization)
        session.add(order)

        if files != None:
            for i in files:
                attachment = Attachment(order=order, path=i, type=typeData)
                session.add(attachment)

        session.commit()

        await bot.send_message(user.tgid, "Ваш заказ создан и добавлен в очередь на проверку модераторами.\n"
                                          "Ожидайте. Вам придёт уведомление")

@dp.callback_query_handler(lambda c: c.data.startswith("cancelCreateProject"), state=CreateOrderState)
async def cancel_create_project(callback_query: types.CallbackQuery, state: FSMContext):
    await bot.answer_callback_query(callback_query.id)
    await state.finish()
    
    await bot.send_message(callback_query.from_user.id, "Создание заказа отменено")
    