from aiogram.fsm.state import State, StatesGroup


class ChangeWalletState(StatesGroup):
    waiting_for_wallet = State()
