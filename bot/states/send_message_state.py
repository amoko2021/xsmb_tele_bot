from aiogram.fsm.state import State, StatesGroup


class SendMessageState(StatesGroup):
    message = State()