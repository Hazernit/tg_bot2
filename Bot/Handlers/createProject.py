from Bot.Handlers.selector import Selector
from Bot.telegram import dp, bot, session
from Bot.database import dbContext
from Bot import get_specialty_panel_for_create_project, get_cancel_create_project
from Bot import CreateOrderState
from Bot.Entities import *
from aiogram import types
from aiogram.dispatcher import FSMContext
from constants import STATES, ROLES

filesLocalStorage = {}

@dp.message_handler(lambda message: message.text == "Создать проект")
async def create_project(message: types.Message):
    user = session.get(message.from_user.id)

    if not user or not user.customer or user.type != "customer":
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
        return

    await bot.send_message(user.tgid, "Введите название проекта", reply_markup=get_cancel_create_project())

    await CreateOrderState.Title.set()

@dp.message_handler(state=CreateOrderState.Title)
@dp.message_handler(lambda message: not message.text.startswith("selectCreateSpecialty"), state=CreateOrderState.Specialization)
async def enter_title(message: types.Message, state: FSMContext):
    user = session.get(message.from_user.id)

    await state.update_data(title=message.text)

    selector = Selector(user, ROLES, enter_specialization, lambda x: ROLES[x], selector_message="Выберите одно направление: ", multiple=False, state=state)
    await selector.start_selector()
    await CreateOrderState.Specialization.set()

async def enter_specialization(user, specialtyId, state=None):
    if not state:
        return

    await state.update_data(specialization=ROLES[specialtyId])

    await bot.send_message(user.tgid, "Введите описание проекта", reply_markup=get_cancel_create_project())

    await CreateOrderState.next()

@dp.message_handler(state=CreateOrderState.Description)
async def enter_description(message: types.Message, state: FSMContext):
    user = session.get(message.from_user.id)

    await state.update_data(description=message.text)

    await bot.send_message(user.tgid, "Пришлите файл для закрепления или пришлите любое сообщение чтоб пропустить этот шаг", reply_markup=get_cancel_create_project())

    await CreateOrderState.next()

@dp.message_handler(state=CreateOrderState.Files, content_types=['document', 'photo', 'text'])
async def enter_file(message: types.Message, state: FSMContext):
    user = session.get(message.from_user.id)
    if message.text != None:
        await bot.send_message(user.tgid, "Введите стоимость проекта", reply_markup=get_cancel_create_project())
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

            await bot.send_message(user.tgid, "Введите стоимость проекта")
            await state.update_data(files=filesLocalStorage[message.from_user.id], typeData=typeData)
            await CreateOrderState.next()
        else:
            filesLocalStorage[message.from_user.id].append(fileData)

            await state.update_data(files=filesLocalStorage[message.from_user.id], typeData=typeData)
    else:
        await bot.send_message(user.tgid, "Введите стоимость проекта")
        await state.update_data(files=[fileData], typeData=typeData)
        await CreateOrderState.next()

@dp.message_handler(lambda message: not message.text.isdigit(), state=CreateOrderState.Budget)
async def invalid(message: types.Message, state: FSMContext):
    await message.reply("Вы должны ввести число без плавающей запятой", reply_markup=get_cancel_create_project())


@dp.message_handler(lambda message: message.text.isdigit(), state=CreateOrderState.Budget)
async def enter_pay(message: types.Message, state: FSMContext):
    user = session.get(message.from_user.id)
    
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

    order = Order(customer=user.customer, title=title, description=description, budget=budget, state=STATES["WAIT"], specialization=specialization)
    dbContext.add(order)

    if files != None:
        for i in files:
            attachment = Attachment(order=order, path=i, type=typeData)
            dbContext.add(attachment)

    dbContext.commit()

    await bot.send_message(user.tgid, "Проект создан и добавлен в очередь на проверку модераторами")

@dp.callback_query_handler(lambda c: c.data.startswith("cancelCreateProject"), state=CreateOrderState)
async def cancel_create_project(callback_query: types.CallbackQuery, state: FSMContext):
    user = session.get(callback_query.from_user.id)
    
    await bot.answer_callback_query(callback_query.id)
    await state.finish()
    
    await bot.send_message(callback_query.from_user.id, "Создание проекта отменено")
    