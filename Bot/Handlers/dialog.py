from aiogram.types import reply_keyboard
from Bot.commission import calculate_commission
from Bot.telegram import dp, bot
from Bot.database import create_new_session
from Bot import get_link_button, get_dialog_panel, get_internal_payment_button
from Bot.Handlers import get_main_markup
from Bot.Entities import *
from aiogram import types
from constants import STATES
from Bot import create_invoice
import logging

logger = logging.getLogger(__name__)

dialogs = []

@dp.callback_query_handler(lambda c: c.data.startswith("startDialog"))
async def start_dialog(callback_query: types.CallbackQuery):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=callback_query.from_user.id).first()

        await bot.answer_callback_query(callback_query.id)

        otherTgid = int(callback_query.data.split()[1])
        projectId = int(callback_query.data.split()[2])

        order = session.query(Order).filter_by(id=projectId).first() if projectId != -1 else None

        for dialog in dialogs:
            if dialog[0] == user.tgid or dialog[1] == user.tgid:
                await bot.send_message(user.tgid, "Вы и так уже в диалоге. Напишите 'Выйти' чтоб выйти из диалога")
                return
            if dialog[0] == otherTgid or dialog[1] == otherTgid:
                await bot.send_message(user.tgid, "Человек уже с кем-то разговаривает")
                return

        dialogs.append((user.tgid, otherTgid, projectId))

        userChat = await bot.get_chat(user.tgid)
        otherUserChat = await bot.get_chat(otherTgid)

        logger.info(f"Started new dialog for users: [{userChat.id}] {userChat.mention} and [{otherUserChat.id}] {otherUserChat.mention} projectId: {projectId}")

        if not order:
            await bot.send_message(user.tgid, "Диалог начат", reply_markup=get_dialog_panel())
            await bot.send_message(otherTgid, "C Вами начал диалог какой-то багет", reply_markup=get_dialog_panel())
            return
            
        if order.customer.tgid == user.tgid:
            await bot.send_message(user.tgid, "Диалог начат", reply_markup=get_dialog_panel(order.executor == None))
            await bot.send_message(otherTgid, "C Вами начал диалог какой-то багет", reply_markup=get_dialog_panel())
        else:
            await bot.send_message(user.tgid, "Диалог начат", reply_markup=get_dialog_panel())
            await bot.send_message(otherTgid, "C Вами начал диалог какой-то багет", reply_markup=get_dialog_panel(order.executor == None))


@dp.message_handler(lambda message: message.text == "Взять исполнителя")
async def take_executor(message: types.Message):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=message.from_user.id).first()

        if not user:
            await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        for dialog in dialogs:
            if dialog[2] == None:
                continue

            order = session.query(Order).filter_by(id=dialog[2]).first()
            if user.tgid == order.customer.tgid:
                if user.tgid == dialog[0]:
                    executorId = dialog[1]
                elif user.tgid == dialog[1]:
                    executorId = dialog[0]

                executor = session.query(Executor).filter_by(tgid=executorId).first()
                order.executor = executor 
                order.state = STATES["FOUND"]

                await bot.send_message(executorId, "Вы выбраны исполнителем")
                await bot.send_message(executorId, "Ожидайте оплаты заказа прежде чем начать работать")

                await bot.send_message(user.tgid, "Вы выбрали исполнителя", reply_markup=get_dialog_panel(False))
                await bot.send_message(user.tgid, f"Вам необходимо оплатить заказ. \nСумма к оплате: {calculate_commission(order.budget)} \nДеньги поступят на сервис, при выполнении заказа и вашего подтверждении деньги будут переведены исполнителю\n"
                                                    "Либо же Вы можете оплатить заказ со внутреннего счёта бота", reply_markup=get_internal_payment_button(order.id))
                    
                invoice = create_invoice(order.customer.tgid, calculate_commission(order.budget), order.title)
                payUrl = invoice["payUrl"]
                order.billId = invoice["billId"]
        
                await bot.send_message(order.customer.tgid, f"Нажмите на кнопку для оплаты с банковских карт", reply_markup=get_link_button("Оплатить", payUrl))

                session.commit()

@dp.message_handler(lambda message: message.text == "Выйти")
async def global_handler(message: types.Message):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=message.from_user.id).first()

        if not user:
            await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        for dialog in dialogs:
            if user.tgid == dialog[0] or user.tgid == dialog[1]:
                await bot.send_message(dialog[0], "Диалог завершен", reply_markup=get_main_markup(dialog[0]))
                await bot.send_message(dialog[1], "Диалог завершен", reply_markup=get_main_markup(dialog[1]))

                userChat = await bot.get_chat(dialog[0])
                otherUserChat = await bot.get_chat(dialog[1])

                logger.info(f"Stopped dialog for users: [{userChat.id}] {userChat.mention} and [{otherUserChat.id}] {otherUserChat.mention}")

                dialogs.remove(dialog)

                

@dp.message_handler(lambda message: True, content_types=['text', 'photo', 'audio', 'voice', 'video', 'document', 'sticker'])
async def global_handler(message: types.Message):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=message.from_user.id).first()

        if not user:
            await bot.send_message(message.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        for dialog in dialogs:
            if user.tgid == dialog[0]:
                from_tgid = dialog[0]
                to_tgid = dialog[1]
            elif user.tgid == dialog[1]:
                from_tgid = dialog[1]
                to_tgid = dialog[0]
            else:
                continue

            if message.content_type == "text":
                await bot.send_message(to_tgid, message.text)

                fromChat = await bot.get_chat(from_tgid)
                toChat = await bot.get_chat(to_tgid)

                logger.info(f"From: [{fromChat.id}] {fromChat.mention} to [{toChat.id}] {toChat.mention}: {message.text}")
            elif message.content_type == "photo":
                await bot.send_photo(to_tgid, message.photo[-1].file_id, caption=message.caption)
            elif message.content_type == "document":
                await bot.send_document(to_tgid, message.document.file_id, caption=message.caption)
            elif message.content_type == "video":
                await bot.send_video(to_tgid, message.video.file_id, caption=message.caption)
            elif message.content_type == "audio":
                await bot.send_audio(to_tgid, message.audio.file_id, caption=message.caption)
            elif message.content_type == "sticker":
                await bot.send_sticker(to_tgid, message.sticker.file_id)
            elif message.content_type == "voice":
                await bot.send_voice(to_tgid, message.voice.file_id)
