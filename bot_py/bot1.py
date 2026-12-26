import json
import os
import random
import re

import telebot
from dotenv import load_dotenv
from telebot import types

import database as db

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
TREASURE_CODE = os.getenv("TREASURE_CODE")
ADMIN_ID = os.getenv("ADMIN_ID")
MINIAPP_URL = os.getenv("MINIAPP_URL", "")
BOT_MODE = os.getenv("BOT_MODE", "dev")

if not BOT_TOKEN:
    raise RuntimeError("Не знайдено BOT_TOKEN у файлі .env!")
if not re.fullmatch(r"\d+:[A-Za-z0-9_-]+", BOT_TOKEN):
    raise RuntimeError(
        "BOT_TOKEN має некоректний формат. Скопіюй повний токен із BotFather "
        "у вигляді числовий_ID:секретна_частина."
    )
if not TREASURE_CODE:
    raise RuntimeError("Не налаштовано TREASURE_CODE у файлі .env!")
if not ADMIN_ID:
    raise RuntimeError("Не налаштовано ADMIN_ID у файлі .env!")

bot = telebot.TeleBot(BOT_TOKEN)
db.init_db()

MOOD_REPLIES = {
    "втомився": "😴 Не здавайся! Зроби невелику перерву!",
    "радію": "😄 Чудово! Продовжуй у тому ж дусі!",
    "боюся": "😨 Не хвилюйся, ти все зможеш!",
    "сумно": "😢 Не засмучуйся, завтра буде новий день!",
}

GUIDE_REPLIES = [
    "Привіт, {name}!",
    "Ти все зможеш, {name}!",
    "Скоро початок завдання, {name}!",
]

SECRET_WORD = "артефакт"

QUEST_TASKS = [
    "Знайди стару мапу, що веде до загубленого водоспаду.",
    "Допоможи мандрівнику відшукати його загублений компас.",
    "Перетни чарівний ліс і принеси звідти незвичайний листок.",
    "Розгадай загадку біля руїн старого замку.",
    "Знайди таємну стежку на вершину гори до заходу сонця.",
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

keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
keyboard.add("😴 Втомився", "😄 Радію")
keyboard.add("😨 Боюся", "😢 Сумно")

HELP_TEXT = (
    "📜 Що вміє твій провідник:\n\n"
    "/start - познайомитися з провідником\n"
    "/help - показати цю довідку\n"
    "/app - відкрити екран асистента\n"
    "/quest - отримати завдання на подорож\n"
    "/progress - переглянути прогрес та історію квестів\n"
    "/inventory або /bag - переглянути наплічник\n"
    "/riddle - отримати загадку мандрівника\n"
    "/treasure - відкрити Стародавню Скарбницю\n"
    "/dice - кинути кубик долі\n"
    "/admin - отримати доступ до адміністративних функцій\n"
    "/gift [ім'я] - подарувати магічний сувенір\n\n"
    "Або просто напиши мені будь-яке повідомлення!"
)


def get_user(message):
    return db.get_or_create_user(str(message.from_user.id), message.from_user.first_name)


def get_guide_title(completed_quests):
    if completed_quests <= 1:
        return "Новачок квесту"
    if completed_quests <= 4:
        return "Досвідчений мандрівник"
    return "Легенда серед провідників"


@bot.message_handler(commands=["start"])
def handle_start(message):
    user_id = str(message.from_user.id)
    record = get_user(message)
    inventory = db.get_inventory(user_id)
    prefix = "[DEV] " if BOT_MODE == "dev" else ""

    if record["completed_quests"] > 0 or inventory:
        text = (
            f"{prefix}З поверненням, {record['first_name']}! 🗺️\n"
            f"Завершено завдань: {record['completed_quests']}. "
            f"Предметів у наплічнику: {len(inventory)}.\n"
            "Напиши /help, щоб подивитися мої можливості."
        )
    else:
        text = (
            f"{prefix}Вітаю у світі пригод, {record['first_name']}! 🗺️\n"
            "Я твій особистий провідник у цьому квесті.\n"
            "Напиши /help, щоб подивитися мої можливості."
        )

    bot.send_message(message.chat.id, text, reply_markup=keyboard)


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(message.chat.id, HELP_TEXT, reply_markup=keyboard)


@bot.message_handler(commands=["app"])
def handle_app(message):
    app_keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    app_keyboard.add(
        types.KeyboardButton(
            "Відкрити екран асистента 🗺️",
            web_app=types.WebAppInfo(url=MINIAPP_URL),
        )
    )
    bot.send_message(
        message.chat.id,
        "🗺️ Екран асистента готовий. Натисни кнопку нижче.",
        reply_markup=app_keyboard,
    )


@bot.message_handler(commands=["progress"])
def handle_progress(message):
    user_id = str(message.from_user.id)
    record = get_user(message)
    inventory = db.get_inventory(user_id)
    history = db.get_quest_history(user_id)[:3]
    items_text = "\n".join(f"- {item}" for item in inventory) or "поки порожньо"
    history_text = (
        "\n".join(
            f"- {entry['completed_at']} — {entry['quest_text']}" for entry in history
        )
        or "ще немає"
    )
    text = (
        f"📊 Прогрес мандрівника {record['first_name']}:\n"
        f"🎖️ Звання: {get_guide_title(record['completed_quests'])}\n"
        f"🏆 Виконано квестів: {record['completed_quests']}\n"
        f"🧩 Розгадано загадок: {record['solved_riddles']}\n"
        f"🎒 Наплічник:\n{items_text}\n\n"
        f"📜 Останні квести:\n{history_text}"
    )
    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["quest"])
def handle_quest(message):
    user_id = str(message.from_user.id)
    get_user(message)
    task = random.choice(QUEST_TASKS)
    db.update_user(user_id, current_quest=task, state="waiting_for_report")
    bot.send_message(
        message.chat.id,
        f"🗺️ Твоє завдання:\n\n{task}\n\nНадішли звіт, коли виконаєш його!",
    )


@bot.message_handler(commands=["inventory", "bag"])
def handle_inventory(message):
    user_id = str(message.from_user.id)
    get_user(message)
    inventory = db.get_inventory(user_id)
    text = "🎒 Твій наплічник:\n" + ("\n".join(f"• {item}" for item in inventory) or "поки порожньо")
    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["riddle"])
def handle_riddle(message):
    user_id = str(message.from_user.id)
    get_user(message)
    riddle = random.choice(RIDDLES)
    db.update_user(
        user_id,
        current_riddle_question=riddle["question"],
        current_riddle_answer=riddle["answer"],
        state="waiting_for_riddle_answer",
    )
    bot.send_message(message.chat.id, f"🧩 {riddle['question']}")


@bot.message_handler(commands=["treasure"])
def handle_treasure(message):
    user_id = str(message.from_user.id)
    get_user(message)
    db.update_user(user_id, state="waiting_for_treasure_code")
    bot.send_message(
        message.chat.id,
        "🏛 Ти стоїш перед зачиненими воротами Стародавньої Скарбниці. "
        "Назви таємне слово-пароль!",
    )


@bot.message_handler(commands=["admin"])
def handle_admin(message):
    if str(message.from_user.id) != ADMIN_ID:
        bot.send_message(message.chat.id, "⛔ У вас немає прав доступу до цієї команди!")
        return

    users = db.get_all_users()
    names = ", ".join(user["first_name"] for user in users) or "немає"
    bot.send_message(
        message.chat.id,
        f"🔐 Адмін-статистика:\nКористувачів: {len(users)}\nІмена: {names}",
    )


@bot.message_handler(commands=["dice"])
def handle_dice(message):
    number = random.randint(1, 6)
    bot.send_message(message.chat.id, f"🎲 Кубик долі показав: {number}! Твоя удача зростає.")


@bot.message_handler(commands=["gift"])
def handle_gift(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) > 1 and parts[1].strip():
        bot.send_message(message.chat.id, f"🎁 Провідник передає магічний сувенір для {parts[1].strip()}!")
    else:
        bot.send_message(
            message.chat.id,
            "⚠️ Вкажи ім'я після команди!\nПравильний формат: /gift [ім'я]",
        )


@bot.message_handler(content_types=["web_app_data"])
def handle_web_app_data(message):
    payload = json.loads(message.web_app_data.data)
    user_id = str(message.from_user.id)
    record = get_user(message)

    if payload.get("type") == "quest":
        task = payload.get("task", "").strip()
        if not task:
            bot.send_message(message.chat.id, "Не вдалося отримати завдання з Mini App.")
            return
        completed = record["completed_quests"] + 1
        db.update_user(user_id, completed_quests=completed, current_quest=None, state="idle")
        db.add_quest_history(user_id, task)
        text = f"✅ Завдання з Mini App зараховано:\n\n{task}"
    elif payload.get("type") == "inventory":
        for item in payload.get("items", []):
            db.add_inventory_item(user_id, item)
        items = db.get_inventory(user_id)
        text = "🎒 Твій наплічник оновлено даними з екрана:\n" + "\n".join(f"- {item}" for item in items)
    else:
        text = "Отримано невідомий тип даних із застосунку."

    bot.send_message(message.chat.id, text)


@bot.message_handler(func=lambda message: bool(message.text) and not message.text.startswith("/"))
def handle_any_message(message):
    user_id = str(message.from_user.id)
    record = get_user(message)

    if record["state"] == "waiting_for_treasure_code":
        if message.text.strip().lower() == TREASURE_CODE.strip().lower():
            db.add_inventory_item(user_id, "Старовинний кубок королів")
            db.update_user(user_id, state="idle")
            bot.send_message(message.chat.id, "🏆 Ворота відчинилися! Ти отримав Старовинний кубок королів.")
        else:
            bot.send_message(message.chat.id, "Замок навіть не ворухнувся. Пароль невірний, спробуй ще раз!")
        return

    if record["state"] == "waiting_for_riddle_answer" and record["current_riddle_answer"]:
        if message.text.strip().lower() == record["current_riddle_answer"].strip().lower():
            solved = record["solved_riddles"] + 1
            db.update_user(
                user_id,
                solved_riddles=solved,
                current_riddle_question=None,
                current_riddle_answer=None,
                state="idle",
            )
            bot.send_message(message.chat.id, f"Вітаю! Ти вгадав загадку!\nРозгадано загадок: {solved}.")
        else:
            bot.send_message(message.chat.id, "Не зовсім так! Спробуй ще раз або подумай уважніше!")
        return

    if record["state"] == "waiting_for_report" and record["current_quest"]:
        task = record["current_quest"]
        completed = record["completed_quests"] + 1
        db.update_user(
            user_id,
            completed_quests=completed,
            current_quest=None,
            state="idle",
        )
        db.add_quest_history(user_id, task)
        bot.send_message(message.chat.id, f"✅ Звіт прийнято! Завдання «{task}» зараховано.")
        return

    text = message.text.lower()
    if SECRET_WORD in text:
        bot.send_message(message.chat.id, "🎉 Вітаю! Ти знайшов секретний артефакт!")
        return

    for mood, reply in MOOD_REPLIES.items():
        if mood in text:
            bot.send_message(message.chat.id, reply, reply_markup=keyboard)
            return

    reply = random.choice(GUIDE_REPLIES)
    bot.send_message(message.chat.id, reply.format(name=message.from_user.first_name), reply_markup=keyboard)


if __name__ == "__main__":
    print("Bot is running...")
    bot.infinity_polling()
