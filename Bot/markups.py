from sqlalchemy.sql.elements import False_
from constants import CRITERIA, ROLES, SUPPORT_URL
from aiogram.types import ReplyKeyboardRemove, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

support_button = InlineKeyboardButton('Поддержка', url=SUPPORT_URL)

def get_start_panel():
    markup = InlineKeyboardMarkup()

    markup.row(
        InlineKeyboardButton("Исполнитель", callback_data="executor"), 
        InlineKeyboardButton("Заказчик", callback_data="customer")
    )

    markup.row(support_button)

    return markup

def get_executor_panel():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)

    markup.row(
        KeyboardButton("Поиск заказов"), 
        KeyboardButton("Мой профиль"), 
        KeyboardButton("Сменить профиль")
    )

    markup.row(KeyboardButton("Активные заказы"))

    markup.row(KeyboardButton('Поддержка'))

    return markup
    
def get_customer_panel():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)

    markup.row(
        KeyboardButton("Создать заказ"),
        KeyboardButton("Мой профиль"), 
        KeyboardButton("Активные заказы")
    )

    markup.row(KeyboardButton("Сменить профиль"))

    markup.row(KeyboardButton('Поддержка'))

    return markup

def get_dialog_panel(show_take = False):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)

    buttons = []

    if show_take:
        buttons.append(KeyboardButton("Взять исполнителя"))

    buttons.append(KeyboardButton("Выйти"))

    markup.row(*buttons)

    return markup

def get_selector_panel(data, apply=True, support=False, cancel=False, cancel_callback_data=None):
    markup = InlineKeyboardMarkup()

    buttons = []
    for i, value in enumerate(data):
        buttons.append(InlineKeyboardButton(value, callback_data=f'select {i}'))

    markup.add(*buttons)

    if apply:
        markup.row(InlineKeyboardButton('Применить', callback_data=f'applySelector'))

    if support:
        markup.row(support_button)

    if cancel and cancel_callback_data:
        markup.row(InlineKeyboardButton('Отмена', callback_data=f'{cancel_callback_data}'))

    return markup

def get_specialty_panel_for_create_project():
    markup = InlineKeyboardMarkup(resize_keyboard = True, selective = True)

    buttons = []
    for i, role in enumerate(ROLES):
        buttons.append(InlineKeyboardButton(role, callback_data=f'selectCreateSpecialty {i}'))

    markup.add(*buttons)
    markup.row(InlineKeyboardButton('Отмена', callback_data='cancelCreateProject'))

    return markup

def get_specialty_panel_for_change_tags():
    markup = InlineKeyboardMarkup(resize_keyboard = True, selective = True)

    buttons = []
    for i, role in enumerate(ROLES):
        buttons.append(InlineKeyboardButton(role, callback_data=f'selectSpecialty {i}'))

    markup.add(*buttons)
    markup.row(InlineKeyboardButton('Применить', callback_data='applyChangeTagsSpecialty'))

    return markup

#-1 значит что проекта нет
def get_project_panel(tgid, projectId = -1, confirmationPay = False, closeProject = False, cancelProject = False):
    markup = InlineKeyboardMarkup(row_width=1)

    buttons = []
    
    if tgid != None:
        buttons.append(InlineKeyboardButton('Начать диалог', callback_data=f'startDialog {tgid} {projectId}'))

    if projectId != -1:
        if confirmationPay:
            buttons.append(InlineKeyboardButton('✅Подтвердить оплату', callback_data=f'confirmationPay {projectId}'))

        if closeProject:
            buttons.append(InlineKeyboardButton('Завершить проект', callback_data=f'closeProject {projectId}'))

        if cancelProject:
            buttons.append(InlineKeyboardButton('Отменить проект', callback_data=f'cancelProject {projectId}'))

    markup.add(*buttons)

    return markup

def get_dialog_profile_panel(isExecutor, registerExecutor = False, registerCustomer = False):
    markup = InlineKeyboardMarkup(row_width=1)

    buttons = []

    buttons.append(InlineKeyboardButton('Вывести деньги', callback_data=f'openWithdrawOfMoney'))
    buttons.append(InlineKeyboardButton('Отзывы', callback_data=f'showAssessments'))

    if isExecutor:
        buttons.append(InlineKeyboardButton('Изменить теги', callback_data=f'startChangeTags'))

    if registerExecutor:
        buttons.append(InlineKeyboardButton('Зарегестрироваться как Исполнитель', callback_data=f'executor'))

    if registerCustomer:
        buttons.append(InlineKeyboardButton('Зарегестрироваться как Заказчик', callback_data=f'customer'))

    markup.add(*buttons)

    return markup

def get_dialog_admin_withdraw_panel(withdrawId, userTgid=None):
    markup = InlineKeyboardMarkup(row_width=1)

    buttons = []

    if userTgid:
        markup.row(InlineKeyboardButton('Начать диалог', callback_data=f'startDialog {userTgid} -1'))
    buttons.append(InlineKeyboardButton('Отменить', callback_data=f'cancelWithdraw {withdrawId}'))
    buttons.append(InlineKeyboardButton('Подтвердить вывод', callback_data=f'applyWithdraw {withdrawId}'))

    markup.add(*buttons)

    return markup

def get_dialog_rating(type, idOrder):
    markup = InlineKeyboardMarkup(row_width=1, resize_keyboard = True)

    buttons = []

    for i in range(1, 6):
        buttons.append(InlineKeyboardButton(str(i), callback_data=f'applyRating {type} {idOrder} {i}'))

    markup.add(*buttons)
    markup.row(InlineKeyboardButton("Отмена", callback_data=f'closeRating'))

    return markup

def get_criteria_markup():
    markup = InlineKeyboardMarkup(row_width=2)

    buttons = []

    for index, item in enumerate(CRITERIA):
        buttons.append(InlineKeyboardButton(str(item), callback_data=f'selectCriteria {index}'))

    markup.add(*buttons)
    markup.row(InlineKeyboardButton('Применить', callback_data='applyCriteria'))

    return markup

def get_cancel_create_project(support = False):
    markup = InlineKeyboardMarkup(row_width=1)

    markup.row(InlineKeyboardButton('Отмена', callback_data='cancelCreateProject'))

    if support:
        markup.row(support_button)

    return markup

def get_admin_manage_project(idOrder, close, customerTgid = None, executorTgid = None):
    markup = InlineKeyboardMarkup(row_width=1)

    if close:
        markup.row(InlineKeyboardButton('Начать диалог с исполнителем', callback_data=f'startDialog {executorTgid} -1'))
        markup.row(InlineKeyboardButton('Начать диалог с заказчиком', callback_data=f'startDialog {customerTgid} -1'))
        markup.row(InlineKeyboardButton('Завершить проект в пользу Исполнителя', callback_data=f'аdminCloseProject {idOrder}'))
        markup.row(InlineKeyboardButton('Завершить проект в пользу Заказчика', callback_data=f'аdminСancelProject {idOrder}'))
    else:
        if customerTgid:
            markup.row(InlineKeyboardButton('Начать диалог', callback_data=f'startDialog {customerTgid} -1'))
        markup.row(InlineKeyboardButton('Отменить проект', callback_data=f'аdminСancelProject {idOrder}'))

    return markup

def get_admin_access_project(idOrder, customerTgid = None):
    markup = InlineKeyboardMarkup(row_width=1)

    if customerTgid:
        markup.row(InlineKeyboardButton('Начать диалог', callback_data=f'startDialog {customerTgid} -1'))

    markup.row(InlineKeyboardButton('Принять', callback_data=f'аdminAccessProject {idOrder}'))
    markup.row(InlineKeyboardButton('Отмена', callback_data=f'аdminСancelProject {idOrder}'))

    return markup


def get_admin_access_executor(idExecutor, userId=None):
    markup = InlineKeyboardMarkup(row_width=1)

    if userId:
        markup.row(InlineKeyboardButton('Начать диалог', callback_data=f'startDialog {userId} -1'))
    markup.row(InlineKeyboardButton('Принять', callback_data=f'аdminAccessExecutor {idExecutor}'))
    markup.row(InlineKeyboardButton('Отмена', callback_data=f'аdminСancelExecutor {idExecutor}'))

    return markup

def get_cancel_payment_button(support = False):
    markup = InlineKeyboardMarkup()

    markup.row(InlineKeyboardButton('Отмена', callback_data=f'cancelPaymentState'))
    if support:
        markup.row(support_button)

    return markup

def get_internal_payment_button(orderId):
    markup = InlineKeyboardMarkup()

    markup.row(InlineKeyboardButton('Оплатить со внутреннего счёта', callback_data=f'paymentInternal {orderId}'))

    return markup

def get_support_button():
    markup = InlineKeyboardMarkup()

    markup.row(support_button)

    return markup

def get_link_button(text, url):
    markup = InlineKeyboardMarkup()

    markup.row(InlineKeyboardButton(text, url=url))

    return markup

def get_payment_markup(url, projectId):
    markup = InlineKeyboardMarkup()

    markup.row(InlineKeyboardButton('Оплатить', url=url))
    markup.row(InlineKeyboardButton('Оплатить со внутреннего счёта', callback_data=f'paymentInternal {projectId}'))

    return markup
