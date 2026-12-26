import json
import os
import random

import telebot
from dotenv import load_dotenv
from telebot import types

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
TREASURE_CODE = os.getenv("TREASURE_CODE")
ADMIN_ID = os.getenv("ADMIN_ID")

if not BOT_TOKEN:
    raise RuntimeError(
        "Не знайдено BOT_TOKEN. Створи файл .env у папці проєкту "
        "та додай BOT_TOKEN=твій_токен."
    )
if not TREASURE_CODE:
    raise RuntimeError("Не налаштовано TREASURE_CODE у файлі .env!")
if not ADMIN_ID:
    raise RuntimeError("Не налаштовано ADMIN_ID у файлі .env!")

USERS_DATA_FILE = os.getenv("USERS_DATA_FILE", "users_data.json")
MINIAPP_URL = os.getenv("MINIAPP_URL", "")
BOT_MODE = os.getenv("BOT_MODE", "dev")


def load_users_data():
    try:
        with open(USERS_DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_users_data(users_data):
    with open(USERS_DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(users_data, file, ensure_ascii=False, indent=2)

def get_or_create_user(users_data, message):
    user_id = str(message.from_user.id)
    if user_id not in users_data:
        users_data[user_id] = {
            "first_name": message.from_user.first_name,
            "state": "idle",
            "completed_quests": 0,
            "current_quest": None,
            "current_riddle": None,
            "inventory": [],
            "solved_riddles": 0,
        }
    else:
        users_data[user_id].setdefault("current_riddle", None)
        users_data[user_id].setdefault("solved_riddles", 0)
    return users_data[user_id]


def get_guide_title(completed_quests):
    if completed_quests <= 1:
        return "Новачок квесту"
    if completed_quests <= 4:
        return "Досвідчений мандрівник"
    return "Легенда серед провідників"


users_data = load_users_data()
riddle_attempts = {}

bot = telebot.TeleBot(BOT_TOKEN)

# -------------------------
# DATA
# -------------------------

MOOD_REPLIES = {
    "втомився": "😴 Не здавайся! Зроби невелику перерву!",
    "радію": "😄 Чудово! Продовжуй у тому ж дусі!",
    "боюся": "😨 Не хвилюйся, ти все зможеш!",
    "сумно": "😢 Не засмучуйся, завтра буде новий день!",
}

DEFAULT_REPLIES = [
    "Привіт, {name}!",
    "Ти все зможеш, {name}!",
    "Скоро початок завдання, {name}!",
]
GUIDE_REPLIES = DEFAULT_REPLIES

SECRET_WORD = "артефакт"

QUEST_TASKS = [
    "Знайди стару мапу, що веде до загубленого водоспаду.",
    "Допоможи мандрівнику відшукати його загублений компас.",
    "Перетни чарівний ліс і принеси звідти незвичайний листок.",
    "Розгадай загадку біля руїн старого замку.",
    "Знайди таємну стежку на вершину гори до заходу сонця.",
]

INVENTORY_POOL = [
    "чарівний компас",
    "старовинна мапа",
    "кришталевий амулет",
    "зілля сміливості",
    "золотий ключ",
    "чарівний ліхтар",
]

RIDDLES = [
    {
        "question": "Не має ніг, а йде; не має рота, а каже, коли час рушати в дорогу. Що це?",
        "answer": "годинник",
    },
    {
        "question": "Чим глибше в землю заходиш, тим вище я росту. Хто я?",
        "answer": "яма",
    },
    {
        "question": "Що можна побачити із заплющеними очима?",
        "answer": "сон",
    },
]


# -------------------------
# KEYBOARD
# -------------------------

keyboard = telebot.types.ReplyKeyboardMarkup(
    resize_keyboard=True
)

keyboard.add("😴 Втомився", "😄 Радію")
keyboard.add("😨 Боюся", "😢 Сумно")


# -------------------------
# HELP TEXT
# -------------------------

HELP_TEXT = (
    "📜 Що вміє твій провідник:\n\n"
    "/start - познайомитися з провідником\n"
    "/help - показати цю довідку\n"
    "/app - відкрити екран асистента\n"
    "/quest - отримати завдання на подорож\n"
    "/progress - переглянути прогрес мандрівника\n"
    "/inventory або /bag - переглянути наплічник\n"
    "/riddle - отримати загадку мандрівника\n"
    "/dice - кинути кубик долі\n"
    "/riddle - отримати загадку мандрівника\n"
    "/admin - отримати доступ до адміністративних функцій\n"
    "/gift [ім'я] - подарувати магічний сувенір\n\n"
    "Або просто напиши мені будь-яке повідомлення!"
)
#----------------------------


@bot.message_handler(commands=["app"])
def handle_app(message):

    # Create a reply keyboard
    app_keyboard = types.ReplyKeyboardMarkup(
        resize_keyboard=True
    )

    # Create a Web App button
    web_app_button = types.KeyboardButton(
        text="Відкрити екран асистента 🗺️",
        web_app=types.WebAppInfo(url=MINIAPP_URL)
    )

    # Add button to keyboard
    app_keyboard.add(web_app_button)

    # Send the keyboard to the user
    bot.send_message(
        message.chat.id,
        "🗺️ Натисни кнопку нижче, щоб відкрити асистента:",
        reply_markup=app_keyboard
    )



# -------------------------
# COMMANDS
# -------------------------

@bot.message_handler(commands=["progress"])
def handle_progress(message):
    record = get_or_create_user(users_data, message)

    if record["inventory"]:
        items_str = "\n".join(f"- {item}" for item in record["inventory"])
    else:
        items_str = "поки порожньо"

    title = get_guide_title(record["completed_quests"])
    text = (
        f"📊 Прогрес мандрівника {record['first_name']}:\n"
        f"🎖️ Звання: {title}\n"
        f"🏆 Виконано квестів: {record['completed_quests']}\n"
        f"🧩 Розгадано загадок: {record['solved_riddles']}\n"
        f"🎒 Наплічник:\n{items_str}"
    )
    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["start"])
def handle_start(message):
    record = get_or_create_user(users_data, message)
    name = record["first_name"]
    prefix = "[DEV] " if BOT_MODE == "dev" else ""

    if record["completed_quests"] > 0 or record["inventory"]:
        text = (
            f"{prefix}З поверненням, {name}! 🗺️\n"
            f"Завершено завдань: {record['completed_quests']}. "
            f"Предметів у наплічнику: {len(record['inventory'])}.\n"
            "Напиши /help, щоб подивитися мої можливості."
        )
    else:
        text = (
            f"{prefix}Вітаю у світі пригод, {name}! 🗺️\n"
            "Я твій особистий провідник у цьому квесті.\n"
            "Напиши /help, щоб подивитися мої можливості."
        )

    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        text,
        reply_markup=keyboard
    )

#-------------------------
@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(
        message.chat.id,
        HELP_TEXT,
        reply_markup=keyboard
    )

#-------------------------
@bot.message_handler(commands=["app"])
def handle_app(message):
    app_keyboard = types.InlineKeyboardMarkup()
    app_keyboard.add(
        types.InlineKeyboardButton(
            "Відкрити екран асистента 🗺️",
            web_app=types.WebAppInfo(url=MINIAPP_URL)
        )
    )

    bot.send_message(
        message.chat.id,
        "🗺️ Екран асистента готовий. Натисни кнопку нижче.",
        reply_markup=app_keyboard
    )

#------------------------- Treasure command --------------------
@bot.message_handler(commands=["treasure"])
def handle_treasure(message):
    record = get_or_create_user(users_data, message)
    record["state"] = "waiting_for_treasure_code"
    save_users_data(users_data)
    bot.send_message(
        message.chat.id,
        "🏛 Ти стоїш перед зачиненими воротами Стародавньої Скарбниці. "
        "Назви таємне слово-пароль!"
    )


@bot.message_handler(commands=["admin"])
def handle_admin(message):
    if str(message.from_user.id) != ADMIN_ID:
        bot.send_message(message.chat.id, "⛔ У вас немає прав доступу до цієї команди!")
        return

    names = ", ".join(record["first_name"] for record in users_data.values()) or "немає"
    bot.send_message(
        message.chat.id,
        f"🔐 Адмін-статистика:\nКористувачів: {len(users_data)}\nІмена: {names}"
    )

@bot.message_handler(commands=["quest"])
def handle_quest(message):
    task = random.choice(QUEST_TASKS)
    record = get_or_create_user(users_data, message)
    record["current_quest"] = task
    record["state"] = "waiting_for_report"
    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        f"🗺️ Твоє завдання:\n\n{task}\n\nНадішли звіт, коли виконаєш його!"
    )

#-------------------------
# Inventory with two command names
@bot.message_handler(commands=["inventory", "bag"])
def handle_inventory(message):
    items = random.sample(INVENTORY_POOL, 3)

    inventory_text = "🎒 Твій наплічник:\n" + "\n".join(
        f"• {item}" for item in items
    )

    bot.send_message(message.chat.id, inventory_text)

#-------------------------
# Riddle command
@bot.message_handler(commands=["riddle"])
def handle_riddle(message):
    record = get_or_create_user(users_data, message)
    riddle = random.choice(RIDDLES)
    user_id = str(message.from_user.id)

    record["current_riddle"] = riddle
    record["state"] = "waiting_for_riddle_answer"
    riddle_attempts[user_id] = 0
    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        f"🧩 {riddle['question']}"
    )

# ------------------------
# Dice command
@bot.message_handler(commands=["dice"])
def handle_dice(message):
    number = random.randint(1, 6)

    bot.send_message(
        message.chat.id,
        f"🎲 Кубик долі показав: {number}! Твоя удача зростає."
    )

#-------------------------
# Gift command with an argument
@bot.message_handler(commands=["gift"])
def handle_gift(message):
    parts = message.text.split(maxsplit=1)

    if len(parts) > 1 and parts[1].strip():
        name = parts[1].strip()

        bot.send_message(
            message.chat.id,
            f"🎁 Провідник передає магічний сувенір для {name}!"
        )
    else:
        bot.send_message(
            message.chat.id,
            "⚠️ Вкажи ім'я після команди!\n"
            "Правильний формат: /gift [ім'я]"
        )


# -------------------------
# MINI APP DATA
# -------------------------

@bot.message_handler(content_types=["web_app_data"])
def handle_web_app_data(message):
    payload = json.loads(message.web_app_data.data)
    record = get_or_create_user(users_data, message)

    if payload.get("type") == "quest":
        task = payload.get("task", "").strip()

        if not task:
            bot.send_message(message.chat.id, "Не вдалося отримати завдання з Mini App.")
            return

        record["current_quest"] = task
        record["state"] = "waiting_for_report"
        text = f"🗺️ Твоє завдання з Mini App:\n\n{task}\n\nНадішли звіт, коли виконаєш його!"

    elif payload.get("type") == "inventory":
        items = payload.get("items", [])
        for item in items:
            if item not in record["inventory"]:
                record["inventory"].append(item)

        items_list = "\n".join(f"- {item}" for item in record["inventory"])
        text = f"🎒 Твій наплічник оновлено даними з екрана:\n{items_list}"

    else:
        text = "Отримано невідомий тип даних із застосунку."

    save_users_data(users_data)
    bot.send_message(message.chat.id, text)
# -------------------------
# GENERAL MESSAGES
# -------------------------

@bot.message_handler(func=lambda message: bool(message.text) and not message.text.startswith("/"))
def handle_any_message(message):

    if not message.text:
        return

    record = get_or_create_user(users_data, message)
    user_id = str(message.from_user.id)

    if record["state"] == "waiting_for_treasure_code":
        answer = message.text.strip().lower()
        correct = TREASURE_CODE.strip().lower()

        if answer == correct:
            treasure = "Старовинний кубок королів"
            if treasure not in record["inventory"]:
                record["inventory"].append(treasure)
            record["state"] = "idle"
            save_users_data(users_data)
            bot.send_message(
                message.chat.id,
                "🏆 Ворота відчинилися! Ти отримав Старовинний кубок королів."
            )
        else:
            bot.send_message(
                message.chat.id,
                "Замок навіть не ворухнувся. Пароль невірний, спробуй ще раз!"
            )
        return
    if record["state"] == "waiting_for_riddle_answer" and record.get("current_riddle"):
        answer = message.text.strip().lower()
        correct = record["current_riddle"]["answer"].strip().lower()

        if answer == correct:
            attempt = riddle_attempts.get(user_id, 0) + 1
            record["solved_riddles"] += 1
            record["current_riddle"] = None
            record["state"] = "idle"
            riddle_attempts.pop(user_id, None)
            save_users_data(users_data)
            bot.send_message(
                message.chat.id,
                f"Вітаю! Ти вгадав загадку з {attempt}-ї спроби!\n"
                f"Розгадано загадок: {record['solved_riddles']}."
            )
        else:
            riddle_attempts[user_id] = riddle_attempts.get(user_id, 0) + 1
            bot.send_message(
                message.chat.id,
                "Не зовсім так! Спробуй ще раз або подумай уважніше!"
            )
        return

    if record["state"] == "waiting_for_report" and record["current_quest"]:
        quest = record["current_quest"]
        record["completed_quests"] += 1
        record["current_quest"] = None
        record["state"] = "idle"
        save_users_data(users_data)
        bot.send_message(
            message.chat.id,
            f"✅ Звіт прийнято! Завдання «{quest}» зараховано."
        )
        return

    text = message.text.lower()
    name = message.from_user.first_name

    # Check secret word
    if SECRET_WORD in text:
        bot.send_message(
            message.chat.id,
            "🎉 Вітаю! Ти знайшов секретний артефакт!"
        )
        return

    # Check mood
    for mood, reply in MOOD_REPLIES.items():

        if mood in text:
            bot.send_message(
                message.chat.id,
                reply,
                reply_markup=keyboard
            )
            return

    # Default response
    reply = random.choice(GUIDE_REPLIES)

    bot.send_message(
        message.chat.id,
        reply.format(name=name),
        reply_markup=keyboard
    )


# -------------------------
# RUN BOT
# -------------------------

if __name__ == "__main__":
    print("Bot is running...")
    bot.infinity_polling()


