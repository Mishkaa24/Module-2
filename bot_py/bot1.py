import json
import random
import telebot
from telebot import types

from config import BOT_TOKEN

bot = telebot.TeleBot(BOT_TOKEN)

MINIAPP_URL = "https://mishkaa24.github.io/bot_html-module2"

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

# New: Riddles for the traveler
RIDDLES = [
    "🧩 Я завжди показую шлях, але сам нікуди не йду. Що я? (Компас)",
    "🧩 Мене розгортають, щоб знайти дорогу, але я не маю ніг. Що я? (Мапа)",
    "🧩 Я високо в небі, освітлюю шлях мандрівникам уночі. Що я? (Місяць)",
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
    "/inventory або /bag - переглянути наплічник\n"
    "/riddle - отримати загадку мандрівника\n"
    "/dice - кинути кубик долі\n"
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

@bot.message_handler(commands=["start"])
def handle_start(message):
    name = message.from_user.first_name

    text = (
        f"Вітаю у світі пригод, {name}! 🗺️\n"
        "Я твій особистий провідник у цьому квесті.\n"
        "Напиши /help, щоб подивитися мої можливості."
    )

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

#-------------------------
@bot.message_handler(commands=["quest"])
def handle_quest(message):
    task = random.choice(QUEST_TASKS)

    bot.send_message(
        message.chat.id,
        f"🗺️ Твоє завдання:\n\n{task}"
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
    riddle = random.choice(RIDDLES)

    bot.send_message(
        message.chat.id,
        riddle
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

    # Get data sent from JavaScript
    data = message.web_app_data.data

    # Convert JSON text into a Python dictionary
    payload = json.loads(data)

    # Check if the received data is inventory
    if payload.get("type") == "inventory":

        # Get the list of items
        items = payload.get("items", [])

        # Check if inventory contains items
        if items:

            # Combine items into a readable message
            inventory_text = "\n• ".join(items)

            # Send inventory back to the user
            bot.send_message(
                message.chat.id,
                "🎒 Твоє спорядження:\n\n• " + inventory_text
            )

        else:
            bot.send_message(
                message.chat.id,
                "🎒 Твій наплічник поки порожній."
            )


# -------------------------
# GENERAL MESSAGES
# -------------------------

@bot.message_handler(func=lambda message: True)
def handle_any_message(message):

    if not message.text:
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
    reply = random.choice(DEFAULT_REPLIES)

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
