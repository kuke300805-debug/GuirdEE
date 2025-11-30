import logging
import re
import random
from math import radians, sin, cos, sqrt, atan2

from telegram import (
    Update,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    BotCommand
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

# ================= CONFIG =================
TOKEN = "8343495925:AAEFHZ90DQe5wQUpO7fZXg4_G6wNdMZJBkY"
ADMIN_CHAT = "1227472071"
LOG_FILE = "analytics.log"

# ================= FACTS =================
DAILY_FACTS = [
    "Петербург — единственный город в мире, где работают фонтаны без насосов. Вода в Петергофе подаётся самотёком с Ропшинских высот!",
    "В Москве больше мостов, чем в Венеции — 463 против 400!",
    "Озеро Байкал содержит 20% мировых запасов пресной воды. Это больше, чем во всех 5 Великих озёрах США вместе взятых.",
    "Уфа — единственный город в мире, стоящий на трёх реках: Белая, Уфа и Дёма.",
    "В Казани находится самая северная мечеть в мире, открытая для молитвы круглый год — Кул-Шариф.",
    "Екатеринбург стоит на границе Европы и Азии — и прямо по городу проходит континентальный рубеж!",
    "В Новосибирске — самый большой зоопарк в России. Там живёт больше 11 000 животных!",
    "Самая длинная набережная в Европе — в Саратове. Её протяжённость — 7 км!",
    "Оренбургский пуховый платок настолько тонкий, что его можно протянуть сквозь обручальное кольцо.",
    "Адлер — не просто курорт. Здесь проходили Олимпийские игры 2014 года!"
]

# ================= LOGGING =================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ],
)

def log(text: str):
    logging.info(text)

# ================= CITY MAP =================
CITY_MAP = {
    "msk": {"name": "Москва", "keys": ["москва", "мск"]},
    "spb": {"name": "Санкт-Петербург", "keys": ["санктпетербург", "питер", "спб"]},
    "ufa": {"name": "Уфа", "keys": ["уфа"]},
    "tu": {"name": "Туймазы", "keys": ["туймазы", "туй"]},
    "okt": {"name": "Октябрьский", "keys": ["октябрьский", "окт"]},
    "kzn": {"name": "Казань", "keys": ["казань", "кз"]},
    "omsk": {"name": "Омск", "keys": ["омск"]},
    "ekb": {"name": "Екатеринбург", "keys": ["екатеринбург", "екб"]},
    "nsk": {"name": "Новосибирск", "keys": ["новосибирск", "нск"]},
    "chel": {"name": "Челябинск", "keys": ["челябинск", "чел"]},
    "samara": {"name": "Самара", "keys": ["самара"]},
    "adler": {"name": "Адлер", "keys": ["адлер"]},
    "belebey": {"name": "Белебей", "keys": ["белебей"]},
    "saratov": {"name": "Саратов", "keys": ["саратов"]},
    "orenburg": {"name": "Оренбург", "keys": ["оренбург"]},
}

# ================= DATA с КООРДИНАТАМИ =====================
DATA = {
    "msk": {
        "еда": [
            {"name": "Сыроварня", "addr": "Тверская ул., 8", "desc": "Крафтовые сыры и вино", "link": "https://maps.app.goo.gl/123", "lat": 55.7585, "lng": 37.6091},
            {"name": "Хачапури и Вино", "addr": "Пятницкая ул., 31", "desc": "Лучшие хачапури", "link": "https://maps.app.goo.gl/456", "lat": 55.7431, "lng": 37.6214},
            {"name": "Квартира 44", "addr": "Баррикадная ул., 2", "desc": "Домашняя кухня", "link": "https://maps.app.goo.gl/789", "lat": 55.7632, "lng": 37.6016}
        ],
        "парки": [
            {"name": "ВДНХ", "addr": "просп. Мира", "desc": "Фонтаны, музеи, аттракционы", "link": "https://maps.app.goo.gl/VDNH", "lat": 55.8272, "lng": 37.6364},
            {"name": "Парк Горького", "addr": "Крымский Вал, 9", "desc": "Велодорожки, пруд", "link": "https://maps.app.goo.gl/Gorky", "lat": 55.7333, "lng": 37.5968}
        ],
        "культура": [
            {"name": "Большой театр", "addr": "Театральная пл., 1", "desc": "Легендарная сцена", "link": "https://maps.app.goo.gl/Bolshoi", "lat": 55.7593, "lng": 37.6192}
        ],
        "отдых": [
            {"name": "Коломенское", "addr": "Андропова, 23", "desc": "Царская усадьба", "link": "https://maps.app.goo.gl/Kolomenskoe", "lat": 55.6667, "lng": 37.6500}
        ],
        "спорт": [
            {"name": "Лужники", "addr": "Лужнецкая наб., 24", "desc": "Главный стадион страны", "link": "https://maps.app.goo.gl/Luzhniki", "lat": 55.7156, "lng": 37.5556}
        ]
    },
    "spb": {
        "еда": [
            {"name": "Пётр и Павел", "addr": "Невский пр., 58", "desc": "Авторская кухня", "link": "https://maps.app.goo.gl/PetrPavel", "lat": 59.9343, "lng": 30.3351},
            {"name": "Пышка", "addr": "Разъезжая ул., 11", "desc": "Легендарные пышки", "link": "https://maps.app.goo.gl/Pishka", "lat": 59.9393, "lng": 30.3154}
        ],
        "парки": [
            {"name": "Летний сад", "addr": "Наб. р. Фонтанки", "desc": "Аллеи и скульптуры", "link": "https://maps.app.goo.gl/LetniySad", "lat": 59.9431, "lng": 30.3356}
        ],
        "культура": [
            {"name": "Эрмитаж", "addr": "Дворцовая наб., 32", "desc": "Один из крупнейших музеев мира", "link": "https://maps.app.goo.gl/Hermitage", "lat": 59.9403, "lng": 30.3150}
        ],
        "отдых": [
            {"name": "Петергоф", "addr": "Санкт-Петербург", "desc": "«Русский Версаль»", "link": "https://maps.app.goo.gl/Peterhof", "lat": 59.8833, "lng": 29.9167}
        ],
        "спорт": [
            {"name": "Крестовский остров", "addr": "Крестовский остров", "desc": "Велодорожки и парки", "link": "https://maps.app.goo.gl/Krestovsky", "lat": 59.9667, "lng": 30.2667}
        ]
    },
    "ufa": {
        "еда": [
            {"name": "Burger House", "addr": "ул. Ленина, 18", "desc": "Лучшие бургеры в Башкортостане!", "link": "https://maps.app.goo.gl/BurgerHouseUfa", "lat": 54.7348, "lng": 55.9456}
        ],
        "парки": [
            {"name": "Парк Ленина", "addr": "Уфа", "desc": "Зелёное сердце города", "link": "https://maps.app.goo.gl/LeninParkUfa", "lat": 54.7391, "lng": 55.9537}
        ],
        "культура": [
            {"name": "Ляля-Тюльпан", "addr": "ул. Мингажевская, 8а", "desc": "Самая большая мечеть Европы", "link": "https://maps.app.goo.gl/LalyaTulpan", "lat": 54.7383, "lng": 55.9435}
        ],
        "отдых": [
            {"name": "Янгантау", "addr": "Башкортостан", "desc": "Священная гора", "link": "https://maps.app.goo.gl/Yangantau", "lat": 53.7500, "lng": 56.5000}
        ],
        "спорт": [
            {"name": "Олимпиец", "addr": "Парковая ул.", "desc": "Спортивные мероприятия", "link": "https://maps.app.goo.gl/Olimpiyets", "lat": 54.7300, "lng": 55.9300}
        ]
    }
}

# ================= UTILS =================
def normalize(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[\u200B-\u200F\uFEFF]", "", text)
    text = re.sub(r"\s+", "", text)
    text = re.sub(r"[^\wа-яё]", "", text)
    return text

def detect_city(text: str):
    for cid, city in CITY_MAP.items():
        for key in city["keys"]:
            if key in text:
                return cid
    return None

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c

def find_nearby_places(user_lat, user_lng, max_dist_km=5):
    results = []
    for city_id, categories in DATA.items():
        for cat_name, places in categories.items():
            for place in places:
                dist = haversine(user_lat, user_lng, place["lat"], place["lng"])
                if dist <= max_dist_km:
                    results.append({
                        "place": place,
                        "city": CITY_MAP[city_id]["name"],
                        "category": cat_name,
                        "distance": round(dist, 1)
                    })
    results.sort(key=lambda x: x["distance"])
    return results

def format_place(place, city, cat):
    cat_emoji = {"еда": "🍜", "парки": "🌳", "культура": "🎭", "отдых": "🏞", "спорт": "⚽"}
    emoji = cat_emoji.get(cat, "📍")
    return f"{emoji} **{place['name']}**\n📍 {place['addr']}\nℹ️ {place['desc']}\n🔗 {place['link']}"

# ================= UI =================
def main_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("🏙 Выбрать город")],
        [KeyboardButton("📍 Найти рядом", request_location=True)]
    ], resize_keyboard=True, one_time_keyboard=False)

def city_keyboard():
    buttons = [[KeyboardButton(text=city["name"])] for city in CITY_MAP.values()]
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def category_keyboard(city_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🍜 Еда", callback_data=f"{city_id}|еда"),
         InlineKeyboardButton("🌳 Парки", callback_data=f"{city_id}|парки")],
        [InlineKeyboardButton("🎭 Культура", callback_data=f"{city_id}|культура"),
         InlineKeyboardButton("⚽ Спорт", callback_data=f"{city_id}|спорт")],
        [InlineKeyboardButton("🏞 Отдых", callback_data=f"{city_id}|отдых")],
        [InlineKeyboardButton("⬅ К выбору города", callback_data="menu")]
    ])

def places_keyboard(city_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⬅ Назад к категориям", callback_data=f"{city_id}|back")]
    ])

# ================= HANDLERS =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    fact = random.choice(DAILY_FACTS)
    welcome = (
        "🌍 Добро пожаловать в **GuidEE**!\n\n"
        f"🧠 **Факт дня**: {fact}\n\n"
        "📍 Выбери город или найди места рядом — я покажу лучшее!"
    )
    await update.message.reply_text(
        welcome,
        parse_mode="Markdown",
        reply_markup=main_keyboard()
    )

async def suggest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📩 Предложите новое место:\n`Город — Категория — Название — Адрес — Описание`\n\n"
        "Пример: *Москва — еда — Кофемания — Тверская 10 — Уютное кофе с панорамой.*"
    )
    context.user_data['suggest_mode'] = True

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg:
        return

    if context.user_data.get('suggest_mode'):
        context.user_data['suggest_mode'] = False
        suggestion = msg.text.strip() if msg.text else ""
        user = msg.from_user
        user_info = f"@{user.username}" if user.username else f"{user.first_name} (id: {user.id})"
        try:
            await context.bot.send_message(chat_id=ADMIN_CHAT, text=f"📬 Новое предложение от {user_info}:\n\n{suggestion}")
            await msg.reply_text("✅ Спасибо! Отправлено админу.")
        except:
            await msg.reply_text("⚠️ Не удалось отправить.")
        return

    if msg.location:
        lat = msg.location.latitude
        lng = msg.location.longitude
        nearby = find_nearby_places(lat, lng, max_dist_km=5)
        if nearby:
            await msg.reply_text(f"📍 Найдено {len(nearby)} мест рядом (в радиусе 5 км):")
            for item in nearby:
                text = format_place(item["place"], item["city"], item["category"])
                await msg.reply_text(text, parse_mode="Markdown", disable_web_page_preview=True)
        else:
            await msg.reply_text("🤔 Поблизости ничего не найдено. Попробуйте в другом месте.")
        await msg.reply_text("Что дальше?", reply_markup=main_keyboard())
        return

    if not msg.text:
        return

    text = msg.text.strip()
    if text == "🏙 Выбрать город":
        await msg.reply_text("Выберите город:", reply_markup=city_keyboard())
        return

    txt = normalize(text)
    city = detect_city(txt)
    if not city:
        await msg.reply_text("Не найден город. Выберите из меню:", reply_markup=main_keyboard())
        return

    await msg.reply_text(
        f"📍 {CITY_MAP[city]['name']}\nВыберите категорию:",
        reply_markup=category_keyboard(city)
    )
    await msg.reply_text(".", reply_markup=ReplyKeyboardRemove())

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "menu":
        await query.message.reply_text("Что дальше?", reply_markup=main_keyboard())
        return

    if "|back" in data:
        city_id = data.split("|")[0]
        await query.message.reply_text(
            "Выберите категорию:",
            reply_markup=category_keyboard(city_id)
        )
        return

    try:
        city, cat = data.split("|")
    except:
        await query.message.reply_text("❌ Ошибка кнопки")
        return

    places = DATA.get(city, {}).get(cat, [])
    if not places:
        await query.message.reply_text("ℹ️ Пока нет информации по этой категории.")
        return

    for place in places:
        text = format_place(place, CITY_MAP[city]["name"], cat)
        await query.message.reply_text(
            text,
            parse_mode="Markdown",
            disable_web_page_preview=True,
            reply_markup=places_keyboard(city)
        )

# ================= MAIN =================
def main():
    app = Application.builder().token(TOKEN).build()

    async def post_init(application: Application):
        await application.bot.set_my_commands([
            BotCommand("start", "🏠 Перезапустить GuidEE"),
            BotCommand("suggest", "➕ Предложить место")
        ])

    app.post_init = post_init

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("suggest", suggest))
    app.add_handler(MessageHandler(filters.TEXT | filters.LOCATION, handle_message))
    app.add_handler(CallbackQueryHandler(handle_callback))

    print("✅ GuidEE запущен! С фактами, поиском рядом и живым UX.")
    app.run_polling()

if __name__ == "__main__":
    main()
