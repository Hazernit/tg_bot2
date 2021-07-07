from Bot import dp, bot, session, dbContext
from Bot import get_start_panel, get_dialog_executor_panel, get_dialog_customer_panel, get_specialty_panel, get_customer_panel, get_executor_panel
from Bot.Entities import *
from aiogram import types
from constants import STATES
from Bot import create_invoice, get_info_invoice

dialogs = []

@dp.callback_query_handler(lambda c: c.data.startswith("startDialog"))
async def select_specialty(callback_query: types.CallbackQuery):
    user = session.get(callback_query.from_user.id)
    await bot.answer_callback_query(callback_query.id)

    if not user:
        await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    projectId = int(callback_query.data.split()[1])
    otherTgid = int(callback_query.data.split()[2])

    for dialog in dialogs:
        if dialog[0] == user.tgid or dialog[1] == user.tgid:
            await bot.send_message(user.tgid, "Вы и так уже в диалоге. Напишите 'Выйти' чтоб выйти из диалога")
            return
        elif dialog[2] == projectId:
            await bot.send_message(user.tgid, "Человек уже с кем-то разговаривает")
            return


    dialogs.append((user.tgid, otherTgid, projectId))

    order = dbContext.query(Order).filter_by(id=projectId).first()

    if order.customer.tgid == user.tgid:
        await bot.send_message(user.tgid, "Диалог начат", reply_markup=get_dialog_customer_panel(order.executor == None))
        await bot.send_message(otherTgid, "C Вами начал диалог какой-то багет", reply_markup=get_dialog_executor_panel())
    else:
        await bot.send_message(user.tgid, "Диалог начат", reply_markup=get_dialog_executor_panel())
        await bot.send_message(otherTgid, "C Вами начал диалог какой-то багет", reply_markup=get_dialog_customer_panel(order.executor == None))


@dp.message_handler(lambda message: message.text == "Взять исполнителя")
async def take_executor(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    for dialog in dialogs:
        order = dbContext.query(Order).filter_by(id=dialog[2]).first()
        if user.tgid == dialog[0]:
            if order.customer.tgid == user.tgid and order.executor_id == None:
                executor = dbContext.query(Executor).filter_by(tgid=dialog[1]).first()

                order.executor = executor 
                order.state = STATES["FOUND"]
                
                await bot.send_message(dialog[1], "Вы выбраны исполнителем")
                await bot.send_message(dialog[1], "Ожидайте оплаты заказа прежде чем начать работать")

                await bot.send_message(order.customer.tgid, "Вы выбрали исполнителя", reply_markup=get_dialog_customer_panel(False))
                await bot.send_message(order.customer.tgid, "Вам необходимо оплатить заказ. Деньги поступят на сервис, при выполнении заказа и вашего подтверждении деньги будут переведены исполнителю")

                invoice = create_invoice(order.customer.tgid, order.budget + ((order.budget / 100) * 10), order.title)
                payUrl = invoice["payUrl"]
                order.billId = invoice["billId"]

                await bot.send_message(order.customer.tgid, f"Ссылка на оплату: {payUrl}")

                dbContext.commit()
        elif user.tgid == dialog[1]:
            if order.customer.tgid == user.tgid and order.executor_id == None:
                executor = dbContext.query(Executor).filter_by(tgid=dialog[0]).first()

                order.executor = executor 
                order.state = STATES["FOUND"]

                await bot.send_message(dialog[0], "Вы выбраны исполнителем")
                await bot.send_message(dialog[0], "Ожидайте оплаты заказа прежде чем начать работать")

                await bot.send_message(order.customer.tgid, "Вы выбрали исполнителя", reply_markup=get_dialog_customer_panel(False))
                await bot.send_message(order.customer.tgid, "Вам необходимо оплатить заказ. Деньги поступят на сервис, при выполнении заказа и вашего подтверждении деньги будут переведены исполнителю")

                invoice = create_invoice(order.customer.tgid, order.budget + ((order.budget / 100) * 10), order.title)
                payUrl = invoice["payUrl"]
                order.billId = invoice["billId"]

                await bot.send_message(order.customer.tgid, f"Ссылка на оплату: {payUrl}")

                dbContext.commit()

@dp.message_handler(lambda message: message.text == "Выйти")
async def global_handler(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    for dialog in dialogs:
        if user.tgid == dialog[0] or user.tgid == dialog[1]:
            await bot.send_message(dialog[0], "Диалог завершен", reply_markup=get_executor_panel())
            await bot.send_message(dialog[1], "Диалог завершен", reply_markup=get_customer_panel())

            dialogs.remove(dialog)

@dp.message_handler(lambda message: True, content_types=['text', 'photo', 'audio', 'voice', 'video', 'document', 'sticker'])
async def global_handler(message: types.Message):
    user = session.get(message.from_user.id)

    if not user:
        await bot.send_message(message.from_user.id, "Вы не зарегестрированы. Пропишите /start")
        return

    for dialog in dialogs:
        if user.tgid == dialog[0]:
            if message.content_type == "text":
                await bot.send_message(dialog[1], message.text)
            elif message.content_type == "photo":
                await bot.send_photo(dialog[1], message.photo[-1].file_id, caption=message.caption)
            elif message.content_type == "document":
                await bot.send_document(dialog[1], message.document.file_id, caption=message.caption)
            elif message.content_type == "video":
                await bot.send_video(dialog[1], message.video.file_id, caption=message.caption)
            elif message.content_type == "audio":
                await bot.send_audio(dialog[1], message.audio.file_id, caption=message.caption)
            elif message.content_type == "sticker":
                await bot.send_sticker(dialog[1], message.sticker.file_id)
            elif message.content_type == "voice":
                await bot.send_voice(dialog[1], message.voice.file_id)
        elif user.tgid == dialog[1]:
            if message.content_type == "text":
                await bot.send_message(dialog[0], message.text)
            elif message.content_type == "photo":
                await bot.send_photo(dialog[0], message.photo[-1].file_id, caption=message.caption)
            elif message.content_type == "document":
                await bot.send_document(dialog[0], message.document.file_id, caption=message.caption)
            elif message.content_type == "video":
                await bot.send_video(dialog[0], message.video.file_id, caption=message.caption)
            elif message.content_type == "audio":
                await bot.send_audio(dialog[0], message.audio.file_id, caption=message.caption)
            elif message.content_type == "sticker":
                await bot.send_sticker(dialog[0], message.sticker.file_id)
            elif message.content_type == "voice":
                await bot.send_voice(dialog[0], message.voice.file_id)

