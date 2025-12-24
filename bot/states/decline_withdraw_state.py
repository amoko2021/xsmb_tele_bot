from aiogram.fsm.state import State, StatesGroup


class DeclineWithdrawState(StatesGroup):
    waiting_for_reason = State()