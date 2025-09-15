import asyncio
import sqlite3
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# Загрузка переменных окружения
load_dotenv()


# Состояния для FSM
class StudentForm(StatesGroup):
    name = State()
    age = State()
    grade = State()


# Инициализация бота
API_TOKEN = os.getenv('BOT_TOKEN')
if not API_TOKEN:
    raise ValueError("Не найден BOT_TOKEN в переменных окружения")

bot = Bot(token=API_TOKEN)
dp = Dispatcher()


# Функция для подключения к базе данных
def get_db_connection():
    conn = sqlite3.connect('school_data.db')
    return conn


# Функция для сохранения студента в базу данных
def save_student_to_db(name, age, grade):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO students (name, age, grade) VALUES (?, ?, ?)",
        (name, age, grade)
    )

    conn.commit()
    conn.close()


# Обработчик команды /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await message.answer("👋 Привет! Я бот для регистрации студентов.\n"
                         "Давайте заполним информацию о вас.\n\n"
                         "Введите ваше имя:")
    await state.set_state(StudentForm.name)


# Обработчик ввода имени
@dp.message(StudentForm.name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Отлично! Теперь введите ваш возраст:")
    await state.set_state(StudentForm.age)


# Обработчик ввода возраста
@dp.message(StudentForm.age)
async def process_age(message: types.Message, state: FSMContext):
    try:
        age = int(message.text)
        if age < 5 or age > 25:
            await message.answer("Пожалуйста, введите корректный возраст (5-25):")
            return

        await state.update_data(age=age)

        # Создаем клавиатуру с классами
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="10А"), KeyboardButton(text="10Б")],
                [KeyboardButton(text="11А"), KeyboardButton(text="11Б")],
                [KeyboardButton(text="9А"), KeyboardButton(text="9Б")]
            ],
            resize_keyboard=True
        )

        await message.answer("Отлично! Теперь выберите ваш класс:", reply_markup=keyboard)
        await state.set_state(StudentForm.grade)

    except ValueError:
        await message.answer("Пожалуйста, введите число для возраста:")


# Обработчик ввода класса
@dp.message(StudentForm.grade)
async def process_grade(message: types.Message, state: FSMContext):
    grade = message.text

    # Получаем все данные из состояния
    data = await state.get_data()
    name = data['name']
    age = data['age']

    # Сохраняем в базу данных
    save_student_to_db(name, age, grade)

    await message.answer(
        f"✅ Отлично! Ваши данные сохранены:\n"
        f"👤 Имя: {name}\n"
        f"🎂 Возраст: {age}\n"
        f"🏫 Класс: {grade}\n\n"
        f"Для новой регистрации нажмите /start",
        reply_markup=types.ReplyKeyboardRemove()
    )

    await state.clear()


# Запуск бота
async def main():
    # Создаем базу данных при запуске
    import create_db
    create_db.create_database()

    print("Бот запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())