from aiogram.fsm.state import State, StatesGroup


class GuessNumberState(StatesGroup):
    waiting_for_number = State()
