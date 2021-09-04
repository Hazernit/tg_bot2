from Bot.telegram import dp, bot
from aiogram import types
import logging

logger = logging.getLogger(__name__)

@dp.errors_handler()
async def info(update, exception):
    logger.critical(update, exception)