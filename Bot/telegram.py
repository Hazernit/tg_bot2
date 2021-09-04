import logging
from aiogram import Bot, Dispatcher, executor, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from .states import CreateOrderState
from configReader import TELEGRAM_API_TOKEN

# Initialize bot and dispatcher
bot = Bot(token=TELEGRAM_API_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)

def start_bot():
    executor.start_polling(dp, skip_updates=True)