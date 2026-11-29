import aiosqlite
import random
from datetime import datetime

DB_NAME = "quiz_club.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                question_text TEXT NOT NULL,
                options TEXT NOT NULL,
                correct_option TEXT NOT NULL
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                category TEXT NOT NULL,
                score INTEGER NOT NULL,
                date_played TEXT NOT NULL
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS current_games (
                user_id INTEGER PRIMARY KEY,
                category TEXT NOT NULL,
                question_ids TEXT NOT NULL,
                current_index INTEGER NOT NULL,
                score INTEGER NOT NULL
            )
        ''')
        await db.commit()
    await seed_questions()

async def seed_questions():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM questions")
        count = (await cursor.fetchone())
        if count[0] > 0:
            return

        initial_questions = [
    ("Python", "Какой тип данных хранит пары «ключ — значение»?", "list;dict;tuple;set", "dict"),
    ("Python", "Как расшифровывается PIP?", "Pip Installs Python;Preferred Installer Program;Python Installation Package;Pip Installs Packages", "Preferred Installer Program"),
    ("Python", "Какое ключевое слово используется для создания функций?", "fun;function;def;lambda", "def"),
    ("Python", "Какой метод добавляет элемент в конец списка?", "add;push;append;insert", "append"),
    ("Python", "Как закомментировать строку в Python?", "//;#;/*;--", "#"),
    ("Python", "Какой тип данных является неизменяемым?", "list;set;dict;tuple", "tuple"),
    ("Python", "Какая библиотека используется для асинхронного программирования?", "requests;time;asyncio;math", "asyncio"),
    ("Python", "Какая встроенная функция возвращает длину объекта?", "size();length();len();count()", "len()"),
    ("Python", "Как проверить, входит ли элемент в список?", "in;contains;has;exists", "in"),
    ("Python", "Какой метод преобразует строку в нижний регистр?", "lower();downcode();toLower();lowercase()", "lower()"),
    ("Python", "Какое исключение возникает при делении на ноль?", "ZeroDivisionError;NullError;ValueError;ArithmeticError", "ZeroDivisionError"),
    ("Python", "С помощью какого оператора можно объединить два словаря в Python 3.9+?", "+;&;|;^", "|"),
    ("Python", "Какой метод удаляет и возвращает последний элемент списка?", "remove;pop;delete;discard", "pop"),
    ("Python", "Что вернет выражение bool([])?", "True;False;None;Error", "False"),
    ("Python", "Какое ключевое слово используется для пропуска цикла?", "pass;break;next;continue", "continue"),
    ("Python", "Какой метод строки разделяет её на список подстрок?", "split;join;divide;slice", "split"),
    ("Python", "Какая функция используется для вывода данных в консоль?", "echo;print;console.log;write", "print"),
    
    ("Логика", "Если у стола отпилить один угол, сколько углов останется?", "3;4;5;6", "5"),
    ("Логика", "Что может путешествовать по свету, оставаясь в одном и том же углу?", "солнце;почтовая марка;ветер;эхо", "почтовая марка"),
    ("Логика", "У отца Марии есть 5 дочерей: Чача, Чичи, Чече, Чочо. Как зовут пятую?", "Чучу;Мария;Чича;Чеча", "Мария"),
    ("Логика", "Что не имеет длины, глубины, ширины, высоты, но его можно измерить?", "время;мысль;температура;возраст", "время"),
    ("Логика", "Шли два отца и два сына, нашли три апельсина. Сколько досталось каждому?", "по половине;по одному;ни одного;два", "по одному"),
    ("Логика", "Какое колесо не крутится при правом развороте машины?", "левое заднее;правое переднее;запасное;все крутятся", "запасное"),
    ("Логика", "Горело 7 свечей. 3 затушили. Сколько свечей осталось?", "0;3;4;7", "7"),
    ("Логика", "Что становится больше, если его поставить вверх ногами?", "число 6;число 9;песочные часы;ничего", "число 6"),
    ("Логика", "Что можно приготовить, но нельзя съесть?", "пирог;обед;домашнее задание;суп", "домашнее задание"),
    ("Логика", "Один яйцо варится 5 минут. Сколько минут будут вариться 4 яйца в одной кастрюле?", "20;10;5;15", "5"),
    ("Логика", "Какой рукой лучше размешивать чай?", "левой;правой;любой;ложкой", "ложкой"),
    ("Логика", "Назовите два дня, в названии которых нет буквы «С» или «В»?", "понедельник и четверг;суббота и воскресенье;пятница и среда;таких дней нет", "понедельник и четверг"),
    ("Логика", "У семи братьев по одной сестре. Сколько всего детей в семье?", "14;8;7;9", "8"),
    ("Логика", "Что всегда идет, но никогда не делает ни шагу?", "человек;время;дождь;поезд", "время"),
    ("Логика", "Чем больше из неё берешь, тем больше она становится. Что это?", "яма;бочка;копилка;сумка", "яма"),
    ("Логика", "На каком языке говорят молча?", "на латыни;на языке жестов;на эсперанто;на древнегреческом", "на языке жестов"),
    ("Логика", "Что принадлежит вам, но другие используют это чаще вас?", "паспорт;номер телефона;имя;деньги", "имя"),
    ("Логика", "Перед кем все люди без исключения снимают шапку?", "перед королем;перед парикмахером;перед судьей;перед президентом", "перед парикмахером"),
    
    ("Общие знания", "Какая планета Солнечной системы самая близкая к Солнцу?", "Венера;Марс;Меркурий;Земля", "Меркурий"),
    ("Общие знания", "В каком океане находится Марианская впадина?", "Атлантический;Индийский;Тихий;Северный Ледовитый", "Тихий"),
    ("Общие знания", "Сколько полос на флаге США?", "10;12;13;50", "13"),
    ("Общие знания", "Какая валюта используется в Японии?", "Юань;Иена;Вон;Доллар", "Иена"),
    ("Общие знания", "Кто написал роман «Война и мир»?", "Достоевский;Пушкин;Толстой;Чехов", "Tolstoy"),
    ("Общие знания", "Какой химический элемент обозначается символом O?", "Золото;Кислород;Олово;Водород", "Кислород"),
    ("Общие знания", "Какой материк самый сухой на Земле?", "Африка;Антарктида;Австралия;Южная Америка", "Австралия"),
    ("Общие знания", "В каком году произошел полет Юрия Гагарина в космос?", "1957;1961;1965;1969", "1961"),
    ("Общие знания", "Какой металл является жидким при комнатной температуре?", "Галлий;Ртуть;Свинец;Натрий", "Ртуть"),
    ("Общие знания", "Какая самая длинная река в мире?", "Амазонка;Нил;Миссисипи;Янцзы", "Амазонка"),
    ("Общие знания", "Какая страна является самой большой по площади?", "Канада;Китай;США;Россия", "Россия"),
    ("Общие знания", "Какое животное считается самым быстрым на суше?", "Лев;Гепард;Антилопа;Страус", "Гепард"),
    ("Общие знания", "В какой стране находятся Великие пирамиды Гизы?", "Мексика;Греция;Египет;Перу", "Египет"),
    ("Общие знания", "Сколько зубов у взрослого человека (в норме)?", "28;30;32;36", "32"),
    ("Общие знания", "Какой газ преобладает в атмосфере Земли?", "Кислород;Азот;Углекислый газ;Водород", "Азот"),
    ("Общие знания", "Кто считается изобретателем периодической таблицы химических элементов?", "Ломоносов;Менделеев;Нобель;Эйнштейн", "Менделеев"),
    ("Общие знания", "В каком городе находится знаменитая Эйфелева башня?", "Лондон;Рим;Берлин;Париж", "Париж"),
    ("Общие знания", "Какая птица не умеет летать, но отлично плавает?", "Страус;Пингвин;Киви;Пеликан", "Пингвин")]

        await db.executemany(
            "INSERT INTO questions (category, question_text, options, correct_option) VALUES (?, ?, ?, ?)",
            initial_questions
        )
        await db.commit()

async def get_quiz_questions(category: str):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT id FROM questions WHERE category = ?", (category,))
        rows = await cursor.fetchall()
        ids = [row['id'] for row in rows]
        return random.sample(ids, min(5, len(ids))) if len(ids) >= 5 else []

async def get_question_by_id(q_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM questions WHERE id = ?", (q_id,))
        return await cursor.fetchone()

async def save_current_game(user_id: int, category: str, q_ids: list):
    q_ids_str = ",".join(map(str, q_ids))
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR REPLACE INTO current_games (user_id, category, question_ids, current_index, score) VALUES (?, ?, ?, 0, 0)",
            (user_id, category, q_ids_str)
        )
        await db.commit()

async def get_current_game(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM current_games WHERE user_id = ?", (user_id,))
        return await cursor.fetchone()

async def update_current_game(user_id: int, current_index: int, score: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE current_games SET current_index = ?, score = ? WHERE user_id = ?",
            (current_index, score, user_id)
        )
        await db.commit()

async def delete_current_game(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM current_games WHERE user_id = ?", (user_id,))
        await db.commit()

async def save_game_result(user_id: int, username: str, category: str, score: int):
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO games (user_id, username, category, score, date_played) VALUES (?, ?, ?, ?, ?)",
            (user_id, username or f"User_{user_id}", category, score, date_str)
        )
        await db.commit()

async def get_user_stats(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        c1 = await db.execute("SELECT COUNT(*) as total, SUM(score) as total_score, MAX(score) as max_score FROM games WHERE user_id = ?", (user_id,))
        stats = await c1.fetchone()
        c2 = await db.execute("SELECT category, COUNT(*) as count FROM games WHERE user_id = ? GROUP BY category ORDER BY count DESC LIMIT 1", (user_id,))
        fav_row = await c2.fetchone()
        fav_category = fav_row['category'] if fav_row else "Нет"
        return stats, fav_category

async def get_leaderboard():
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute('''
            SELECT username, MAX(score) as top_score 
            FROM games 
            GROUP BY user_id 
            ORDER BY top_score DESC 
            LIMIT 10
        ''')
        return await cursor.fetchall()