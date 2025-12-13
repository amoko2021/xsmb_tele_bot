from aiogram.fsm.state import State, StatesGroup


class AmountState(StatesGroup):
    amount = State()
