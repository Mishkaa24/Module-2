// Telegram Web App
const tg = window.Telegram?.WebApp;

let currentInventory = [];
let currentTask = "";
let pendingData = null;

if (tg) {
    tg.ready();
    tg.expand();
    tg.MainButton.hide();

    tg.MainButton.onClick(() => {
        if (!pendingData) return;

        tg.sendData(JSON.stringify(pendingData));
        pendingData = null;
    });
}

function applyTelegramTheme() {
    if (!tg?.themeParams) return;

    document.documentElement.style.setProperty(
        "--bg-color",
        tg.themeParams.bg_color || "#080808"
    );
    document.documentElement.style.setProperty(
        "--text-color",
        tg.themeParams.text_color || "#f5f5f5"
    );
}

applyTelegramTheme();

function showSendButton(data, label) {
    pendingData = data;

    if (!tg) return;

    tg.MainButton.setText(label);
    tg.MainButton.show();
}

const QUEST_TASKS = [
    "Знайди загублений ключ у старій вежі до заходу сонця.",
    "Проведи караван через туманний ліс, оминаючи пастки.",
    "Розшифруй руни на дверях підземного храму.",
    "Врятуй мандрівника з пазурів болотного дракона.",
    "Доберися до маяка і запали вогонь, поки шторм не накрив берег."
];

const INVENTORY_POOL = [
    "Сталевий меч",
    "Щит вартового",
    "Зілля зцілення",
    "Ліхтар мандрівника",
    "Мотузка",
    "Карта підземель"
];

const MOOD_PHRASES = [
    "Сповнений енергії та готовий підкорювати гори!",
    "Задумливо дивлюся на зоряне небо...",
    "Трохи втомився біля багаття, але чекаю на похід.",
    "Сьогодні чудовий день для нових пригод!",
    "Відчуваю, що попереду нас чекає щось цікаве!"
];

const questText = document.getElementById("quest-text");
const questButton = document.getElementById("quest-button");
const inventoryList = document.getElementById("inventory-list");
const inventoryButton = document.getElementById("inventory-button");
const moodText = document.getElementById("mood-text");
const moodButton = document.getElementById("mood-button");
const questTime = document.getElementById("quest-time");
const inventoryTime = document.getElementById("inventory-time");
const moodTime = document.getElementById("mood-time");

let clickCount = 0;
const clickCountText = document.getElementById("click-count");

function updateStats(timestamp) {
    clickCount++;
    clickCountText.textContent = clickCount;
    timestamp.textContent = "Оновлено о " + new Date().toLocaleTimeString();
}

questButton.addEventListener("click", () => {
    const index = Math.floor(Math.random() * QUEST_TASKS.length);
    currentTask = QUEST_TASKS[index];
    questText.textContent = currentTask;
    updateStats(questTime);

    showSendButton(
        { type: "quest", task: currentTask },
        "Надіслати завдання в чат 🗺️"
    );
});

inventoryButton.addEventListener("click", () => {
    const pool = INVENTORY_POOL.slice();
    const selected = [];

    while (selected.length < 3) {
        const index = Math.floor(Math.random() * pool.length);
        selected.push(pool.splice(index, 1)[0]);
    }

    currentInventory = selected;
    inventoryList.replaceChildren();

    currentInventory.forEach((item) => {
        const listItem = document.createElement("li");
        listItem.textContent = item;
        inventoryList.appendChild(listItem);
    });

    updateStats(inventoryTime);

    showSendButton(
        { type: "inventory", items: currentInventory.slice() },
        "Надіслати спорядження в чат 🎒"
    );
});

moodButton.addEventListener("click", () => {
    const index = Math.floor(Math.random() * MOOD_PHRASES.length);
    moodText.textContent = MOOD_PHRASES[index];
    updateStats(moodTime);
});
