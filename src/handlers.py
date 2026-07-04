from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext

from src.keyboards import start_keyboard, confirm_keyboard

router = Router()

users_data = {}

class Register(StatesGroup):
    name = State()
    age = State()

@router.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Для начала работы нажмите кнопку ниже.",
        reply_markup=start_keyboard
    )
@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "/start - начать работу\n"
        "/help - список команд\n"
        "/profile - показать профиль"
    )
@router.message(Command("profile"))
async def profile(message: Message):
    user_id = message.from_user.id

    if user_id not in users_data:
        await message.answer(
            "Вы еще не зарегистрированы. Нажмите кномпу ниже.",
            reply_markup=start_keyboard

        )
        return
    user = users_data[user_id]
    await message.answer(
        f"Ваш профиль:\n"
        f"Имя: {user['name']}\n"
        f"Возраст: {user['age']}"
    )

@router.message(F.text == "Зарегистрироваться")
async def register(message: Message, state: FSMContext):
    await state.set_state(Register.name)
    await message.answer("Введите ваше имя:")

@router.message(Register.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Register.age)
    await message.answer("Введите ваш возраст:")

@router.message(Register.age)
async def get_age(message: Message, state: FSMContext):

    if not message.text.isdigit():
        await message.answer(
            "Возраст должен быть числом. Попробуйте снова:"
        )
        return

    await state.update_data(age=int(message.text))

    data = await state.get_data()

    await message.answer(
        f"Ваши данные:\n"
        f"Имя — {data['name']}\n"
        f"Возраст — {data['age']}",
        reply_markup=confirm_keyboard
    )

@router.callback_query(F.data == "confirm")
async def confirm(callback: CallbackQuery, state: FSMContext):

    data = await state.get_data()

    users_data[callback.from_user.id] = data

    await callback.answer()

    await callback.message.answer("Регистрация завершена")
    await state.clear()

@router.callback_query(F.data == "restart")
async def restart(callback: CallbackQuery, state: FSMContext):

    await callback.answer()

    await state.clear()

    await state.set_state(Register.name)

    await callback.message.answer(
        "Введите ваше имя:"
    )