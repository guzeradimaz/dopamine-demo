from aiogram.fsm.state import State, StatesGroup


class Client(StatesGroup):
    ask_admin = State()


class Admin(StatesGroup):
    reply = State()
