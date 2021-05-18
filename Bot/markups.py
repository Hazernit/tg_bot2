from aiogram.types.inline_keyboard import InlineKeyboardMarkup, InlineKeyboardButton

def get_start_panel():
    markup = InlineKeyboardMarkup()

    executor_button = InlineKeyboardButton("Исполнитель", callback_data="executor")
    customer_button = InlineKeyboardButton("Заказчик", callback_data="customer")

    markup.row(executor_button, customer_button)

    return markup