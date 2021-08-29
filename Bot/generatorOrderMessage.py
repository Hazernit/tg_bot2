from Bot import bot
from Bot.Entities import *
from aiogram import types

async def send_order_message(tgid: int, order: Order, text: str, reply_markup: types.InlineKeyboardMarkup = None):
    if len(order.attachments) > 1:
        media = types.MediaGroup()

        for attachment in order.attachments:
            if attachment.type == "photo":
                media.attach_photo(attachment.path)
            elif attachment.type == "document":
                media.attach_document(attachment.path)

        await bot.send_media_group(tgid, media)
        await bot.send_message(tgid, text, reply_markup=reply_markup)
    elif len(order.attachments) == 1:
        if order.attachments[0].type == "photo":
            await bot.send_photo(tgid, order.attachments[0].path, caption=text, reply_markup=reply_markup)
        elif order.attachments[0].type == "document":
            await bot.send_document(tgid, order.attachments[0].path, caption=text, reply_markup=reply_markup)
    else:
        await bot.send_message(tgid, text, reply_markup=reply_markup)
