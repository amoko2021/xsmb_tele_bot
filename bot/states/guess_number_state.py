from aiogram.fsm.state import State, StatesGroup


class GuessState(StatesGroup):
    choosing = State()
