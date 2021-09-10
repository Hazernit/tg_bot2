from aiogram.types import ParseMode

from Bot.telegram import dp, bot
from Bot import get_selector_panel
from Bot.database import create_new_session
from Bot.Entities import *
from aiogram import types

localStorage = {}

class Selector:
    def __init__(
        self, 
        user_tgid : str, 
        data : list, 
        callback_answer_function, 
        callback_print_function, 
        apply : bool = True,
        support : bool = False, 
        cancel : bool = False, 
        cancel_callback_data : str = None,
        multiple = True,
        selector_message = "Выберите: ",
        is_null_answer = False,
        **kwargs
    ) -> None:
        self.user_tgid = user_tgid 
        self.data = data 
        self.callback_answer_function = callback_answer_function
        self.callback_print_function = callback_print_function
        self.apply = apply
        self.support = support
        self.cancel = cancel
        self.cancel_callback_data = cancel_callback_data
        self.multiple = multiple
        self.selector_message = selector_message
        self.is_null_answer = is_null_answer
        self.kwargs = kwargs

        self.storage = []

    async def start_selector(self):
        localStorage[self.user_tgid] = self

        await bot.send_message(self.user_tgid, self.selector_message, reply_markup=get_selector_panel(self.data, apply=self.apply, support=self.support, cancel=self.cancel, cancel_callback_data=self.cancel_callback_data))




@dp.callback_query_handler(lambda c: c.data == "applySelector", state="*")
async def applySelector(callback_query: types.CallbackQuery):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=callback_query.from_user.id).first()
        
        await bot.answer_callback_query(callback_query.id)

        if not user:
            await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        if not user.tgid in localStorage:
            await bot.send_message(callback_query.from_user.id, "Вы уже выбирали")
            return

        selector = localStorage[user.tgid]

        if not selector.is_null_answer:
            if selector.multiple and len(selector.storage) == 0:
                await bot.send_message(callback_query.from_user.id, "Вы ничего не выбрали")
                return
            if not selector.multiple and isinstance(selector.storage, list):
                await bot.send_message(callback_query.from_user.id, "Вы ничего не выбрали")
                return

        await selector.callback_answer_function(selector.user_tgid, selector.storage, **selector.kwargs)

        localStorage.pop(user.tgid)

@dp.callback_query_handler(lambda c: c.data.startswith("select "), state="*")
async def select(callback_query: types.CallbackQuery):
    with create_new_session() as session:
        user = session.query(User).filter_by(tgid=callback_query.from_user.id).first()

        await bot.answer_callback_query(callback_query.id)

        if not user:
            await bot.send_message(callback_query.from_user.id, "Вы не зарегестрированы. \nПропишите /start")
            return

        if not user.tgid in localStorage:
            await bot.send_message(callback_query.from_user.id, "Вы уже выбирали")
            return

        selector = localStorage[user.tgid]

        selectId = int(callback_query.data.split()[1])

        if selector.multiple:
            for value in selector.storage:
                if value == selectId:
                    selector.storage.remove(value)

                    await bot.send_message(user.tgid, f"Убрано {selector.callback_print_function(selectId)}")
                    return

            selector.storage.append(selectId)

            await bot.send_message(user.tgid, f"Добавлено {selector.callback_print_function(selectId)}")
        else:
            selector.storage = selectId
            await bot.send_message(user.tgid, f"Выбрано _{selector.callback_print_function(selectId)}_\n"
                                              f"Для подтверждения нажмите *«Применить»*",parse_mode=ParseMode.MARKDOWN)

            if not selector.apply:
                applySelector(callback_query)