from aiogram.fsm.state import State, StatesGroup


class SendMessageState(StatesGroup):
    user_id = State()
    message = State()