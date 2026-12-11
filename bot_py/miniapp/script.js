
// Telegram Web App
const tg = window.Telegram?.WebApp;

// Поточний інвентар
let currentInventory = [];

// Ініціалізація Telegram
if (tg) {
    tg.ready();
    tg.expand();

    // Спочатку ховаємо кнопку відправлення
    tg.MainButton.hide();

    // Обробник натискання Telegram MainButton
    tg.MainButton.onClick(() => {
        if (currentInventory.length > 0) {
            const data = {
                type: "inventory",
                items: currentInventory
            };

            // Відправляємо інвентар боту
            tg.sendData(JSON.stringify(data));
        }
    });
}

// Адаптація під тему Telegram
function applyTelegramTheme() {
    if (tg?.themeParams) {
        document.documentElement.style.setProperty(
            '--bg-color',
            tg.themeParams.bg_color || '#080808'
        );

        document.documentElement.style.setProperty(
            '--text-color',
            tg.themeParams.text_color || '#f5f5f5'
        );
    }
}

applyTelegramTheme();

// Список завдань
const QUEST_TASKS = [
    "Знайди загублений ключ у старій вежі до заходу сонця.",
    "Проведи караван через туманний ліс, оминаючи пастки.",
    "Розшифруй руни на дверях підземного храму.",
    "Врятуй мандрівника з пазурів болотного дракона.",
    "Доберися до маяка і запали вогонь, поки шторм не накрив берег."
];

// Предмети для наплічника
const INVENTORY_POOL = [
    "Сталевий меч",
    "Щит вартового",
    "Зілля зцілення",
    "Ліхтар мандрівника",
    "Мотузка",
    "Карта підземель"
];

// Фрази настрою
const MOOD_PHRASES = [
    "Сповнений енергії та готовий підкорювати гори!",
    "Задумливо дивлюся на зоряне небо...",
    "Трохи втомився біля багаття, але чекаю на похід.",
    "Сьогодні чудовий день для нових пригод!",
    "Відчуваю, що попереду нас чекає щось цікаве!"
];

// HTML-елементи
const questText = document.getElementById("quest-text");
const questButton = document.getElementById("quest-button");

const inventoryList = document.getElementById("inventory-list");
const inventoryButton = document.getElementById("inventory-button");

const moodText = document.getElementById("mood-text");
const moodButton = document.getElementById("mood-button");

// Елементи часу
const questTime = document.getElementById("quest-time");
const inventoryTime = document.getElementById("inventory-time");
const moodTime = document.getElementById("mood-time");

// Лічильник дій
let clickCount = 0;
const clickCountText = document.getElementById("click-count");

// Оновлення статистики та часу
function updateStats(timestamp) {
    clickCount++;
    clickCountText.textContent = clickCount;

    timestamp.textContent =
        "Оновлено о " + new Date().toLocaleTimeString();
}

// Генерація нового завдання
questButton.addEventListener("click", () => {
    const index = Math.floor(Math.random() * QUEST_TASKS.length);

    questText.textContent = QUEST_TASKS[index];

    updateStats(questTime);
});

// Перевірка наплічника
inventoryButton.addEventListener("click", () => {
    const pool = INVENTORY_POOL.slice();
    const selected = [];

    // Випадковий вибір трьох різних предметів
    while (selected.length < 3) {
        const index = Math.floor(Math.random() * pool.length);
        selected.push(pool.splice(index, 1)[0]);
    }

    // Зберігаємо предмети в поточному інвентарі
    currentInventory = selected;

    // Очищаємо попередній список
    inventoryList.replaceChildren();

    // Виводимо предмети на сторінку
    currentInventory.forEach((item) => {
        const listItem = document.createElement("li");

        listItem.textContent = item;
        inventoryList.appendChild(listItem);
    });

    // Налаштовуємо кнопку Telegram
    if (tg) {
        tg.MainButton.setText("Надіслати спорядження в чат 🎒");
        tg.MainButton.show();
    }

    updateStats(inventoryTime);
});

// Визначення настрою провідника
moodButton.addEventListener("click", () => {
    const index = Math.floor(Math.random() * MOOD_PHRASES.length);

    moodText.textContent = MOOD_PHRASES[index];

    updateStats(moodTime);
});
