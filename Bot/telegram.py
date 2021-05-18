import logging
from Bot import get_start_panel
from aiogram import Bot, Dispatcher, executor, types

API_TOKEN = '1788814867:AAHyNrkMRUxNKqy6OU6Jz4MFXoFAr-Ukoqw'

# Configure logging
logging.basicConfig(level=logging.INFO)

# Initialize bot and dispatcher
bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)


@dp.message_handler(commands=['start', 'help'])
async def send_welcome(message: types.Message):
    await message.answer(f'Здравствуйте, {message.from_user.full_name}!\n'
                         f'Задача этого сервиса -  помогать студентам и школьникам в учебе.\n'
                         f'Выполнение контрольных, задач, курсовых, рефератов и других заданий.\n'
                         f'Задания будут выполнять живые люди, а это значит, '
                         f'что преподаватель не сможет обвинить вас в списывании из интернета.\n'
                         f'Так же вы сможете самостоятельно выбирать себе помощника и договариваться с ним о стоимости работы.\n'
                         f'Или же стать помощником для кого-либо.\n'
                         f'Учитесь и зарабатывайте вместе с нами!', reply_markup=get_start_panel())

@dp.message_handler()
async def echo(message: types.Message):
    await message.answer(message.text)

def start_bot():
    executor.start_polling(dp, skip_updates=True)