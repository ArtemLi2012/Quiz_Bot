import asyncio
import logging
import db

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder



BOT_TOKEN = "ВАШ_ТОКЕН_СЮДА"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

class QuizStates(StatesGroup):
    main_menu = State()
    choosing_category = State()
    in_quiz = State()

def kb_main_menu():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🎯 Начать викторину", callback_data="menu_start_quiz"))
    builder.row(InlineKeyboardButton(text="📊 Моя статистика", callback_data="menu_stats"))
    builder.row(InlineKeyboardButton(text="🏆 Таблица лидеров", callback_data="menu_leaderboard"))
    builder.row(InlineKeyboardButton(text="ℹ️ Правила", callback_data="menu_rules"))
    return builder.as_markup()

def kb_categories_menu():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🐍 Python", callback_data="cat_Python"))
    builder.row(InlineKeyboardButton(text="🧠 Логика", callback_data="cat_Логика"))
    builder.row(InlineKeyboardButton(text="🌍 Общие знания", callback_data="cat_Общие знания"))
    builder.row(InlineKeyboardButton(text="← Главное меню", callback_data="go_to_menu"))
    return builder.as_markup()

def kb_quiz_options(options: list, q_index: int):
    builder = InlineKeyboardBuilder()
    for idx, option in enumerate(options):
        builder.row(InlineKeyboardButton(text=option, callback_data=f"ans_{q_index}_{idx}"))
    return builder.as_markup()

def kb_back_to_menu():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="go_to_menu"))
    return builder.as_markup()

def kb_leaderboard_menu():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔄 Обновить", callback_data="menu_leaderboard"))
    builder.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="go_to_menu"))
    return builder.as_markup()

def kb_end_game_menu():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔁 Играть ещё", callback_data="menu_start_quiz"))
    builder.row(InlineKeyboardButton(text="🏆 Таблица лидеров", callback_data="menu_leaderboard"))
    builder.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="go_to_menu"))
    return builder.as_markup()

@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.set_state(QuizStates.main_menu)
    await message.answer(
        "👋 **Добро пожаловать в Квиз-клуб!**\nПрокачайте свои знания и поборитесь за первое место в рейтинге.", 
        reply_markup=kb_main_menu(), parse_mode="Markdown"
    )

@dp.callback_query(F.data == "go_to_menu")
async def process_go_to_menu(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(QuizStates.main_menu)
    await callback.message.edit_text(
        "🎯 Вы в **Главном меню**. Выберите интересующий раздел:", 
        reply_markup=kb_main_menu(), parse_mode="Markdown"
    )

@dp.callback_query(F.data == "menu_rules")
async def process_rules(callback: CallbackQuery):
    await callback.answer()
    rules = (
        "ℹ️ **Правила викторины:**\n\n"
        "1. Выберите категорию вопросов.\n"
        "2. Вам будет предложено **5 случайных вопросов**.\n"
        "3. На каждый вопрос есть один верный вариант.\n"
        "4. За верный ответ дается **1 очко**.\n\n"
        "Удачи!"
    )
    await callback.message.edit_text(rules, reply_markup=kb_back_to_menu(), parse_mode="Markdown")

@dp.callback_query(F.data == "menu_start_quiz")
async def process_choose_category(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(QuizStates.choosing_category)
    await callback.message.edit_text("📌 **Выберите тему викторины:**", reply_markup=kb_categories_menu(), parse_mode="Markdown")

@dp.callback_query(F.data.startswith("cat_"), QuizStates.choosing_category)
async def start_quiz_session(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    category = callback.data.split("_")[1]
    
    q_ids = await db.get_quiz_questions(category)
    if not q_ids or len(q_ids) < 5:
        await callback.message.edit_text(f"❌ В категории '{category}' недостаточно вопросов.", reply_markup=kb_back_to_menu())
        return

    await db.save_current_game(callback.from_user.id, category, q_ids)
    await state.set_state(QuizStates.in_quiz)
    await send_question(callback.message, callback.from_user.id, 0, 0, "")

async def send_question(message: Message, user_id: int, q_index: int, current_score: int, prefix_text: str):
    game = await db.get_current_game(user_id)
    if not game:
        await message.edit_text("💥 Сессия игры не найдена.", reply_markup=kb_back_to_menu())
        return

    q_ids = list(map(int, game['question_ids'].split(',')))
    
    if q_index >= 5:
        name = message.chat.first_name or f"User_{user_id}"
        await db.save_game_result(user_id, name, game['category'], current_score)
        await db.delete_current_game(user_id)
        
        feedback = "Отличная работа! 🔥" if current_score >= 4 else "Хороший результат! 👍" if current_score >= 2 else "Можно лучше! 💪"
        await message.edit_text(
            f"{prefix_text}🏁 **Викторина завершена!**\n\nКатегория: *{game['category']}*\nВаш результат: **{current_score} из 5**\n\n{feedback}", 
            reply_markup=kb_end_game_menu(), parse_mode="Markdown"
        )
        return

    q_data = await db.get_question_by_id(q_ids[q_index])
    options = q_data['options'].split(';')
    
    text = (
        f"{prefix_text}📋 **Вопрос {q_index + 1} из 5**\nКатегория: *{game['category']}*\n\n"
        f"{q_data['question_text']}\n\nТекущий счёт: **{current_score}**"
    )
    await message.edit_text(text, reply_markup=kb_quiz_options(options, q_index), parse_mode="Markdown")

@dp.callback_query(F.data.startswith("ans_"), QuizStates.in_quiz)
async def process_answer(callback: CallbackQuery, state: FSMContext):
    data_parts = callback.data.split("_")
    btn_q_index = int(data_parts[1])
    ans_index = int(data_parts[2])

    user_id = callback.from_user.id
    game = await db.get_current_game(user_id)

    if not game or game['current_index'] != btn_q_index:
        await callback.answer("⚠️ Эта кнопка устарела!", show_alert=True)
        return

    await callback.answer()
    
    q_ids = list(map(int, game['question_ids'].split(',')))
    q_data = await db.get_question_by_id(q_ids[btn_q_index])
    options = q_data['options'].split(';')
    
    chosen_answer = options[ans_index]
    is_correct = (chosen_answer == q_data['correct_option'])
    
    new_score = game['score'] + (1 if is_correct else 0)
    next_index = btn_q_index + 1
    
    await db.update_current_game(user_id, next_index, new_score)
    
    if next_index >= 5:
        await state.set_state(QuizStates.main_menu)
    
    status_str = f"✅ **Верно!** ({q_data['correct_option']})\n\n" if is_correct else f"❌ **Неверно!** Правильно: *{q_data['correct_option']}*\n\n"
    await send_question(callback.message, user_id, next_index, new_score, status_str)

@dp.callback_query(F.data == "menu_stats")
async def process_stats(callback: CallbackQuery):
    await callback.answer()
    stats, fav_category = await db.get_user_stats(callback.from_user.id)
    
    if not stats or stats['total'] == 0:
        await callback.message.edit_text("📊 **Ваша статистика**\n\n😮 Вы ещё не сыграли ни одной викторины.", reply_markup=kb_back_to_menu(), parse_mode="Markdown")
        return

    text = (
        f"📊 **Ваша статистика**\n\nСыграно викторин: **{stats['total']}**\n"
        f"✅ Всего правильных ответов: **{stats['total_score']}**\n"
        f"🏆 Лучший результат: **{stats['max_score']} из 5**\nЛюбимая категория: **{fav_category}**"
    )
    await callback.message.edit_text(text, reply_markup=kb_back_to_menu(), parse_mode="Markdown")

@dp.callback_query(F.data == "menu_leaderboard")
async def process_leaderboard(callback: CallbackQuery):
    await callback.answer()
    leaders = await db.get_leaderboard()
    
    if not leaders:
        await callback.message.edit_text("🏆 **Таблица лидеров**\n\nРейтинг пока пуст.", reply_markup=kb_leaderboard_menu(), parse_mode="Markdown")
        return
        
    text = "🏆 **Таблица лидеров**\n\n"
    for i, row in enumerate(leaders, 1):
        text += f"{i}. {row['username']} — **{row['top_score']}/5**\n"
    await callback.message.edit_text(text, reply_markup=kb_leaderboard_menu(), parse_mode="Markdown")

async def main():
    await db.init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
