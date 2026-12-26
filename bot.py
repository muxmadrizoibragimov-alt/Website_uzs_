from aiohttp import web 
import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])

dp = Dispatcher(storage=MemoryStorage())


class OrderStates(StatesGroup):
    service = State()
    details = State()
    phone = State()


menu_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🛒 Buyurtma berish"), KeyboardButton(text="🌐 Xizmatlar")],
        [KeyboardButton(text="💼 Portfolio"), KeyboardButton(text="📞 Aloqa")],
        [KeyboardButton(text="ℹ️ Haqida")],
    ],
    resize_keyboard=True,
)

service_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Veb-sayt"), KeyboardButton(text="Telegram bot")],
        [KeyboardButton(text="Logo / Dizayn"), KeyboardButton(text="AI video")],
        [KeyboardButton(text="❌ Bekor qilish")],
    ],
    resize_keyboard=True,
)

phone_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)],
        [KeyboardButton(text="❌ Bekor qilish")],
    ],
    resize_keyboard=True,
)


@dp.message(CommandStart())
async def start_handler(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"Salom, {message.from_user.full_name}! Kerakli bo‘limni tanlang:",
        reply_markup=menu_keyboard,
    )


@dp.message(F.text == "❌ Bekor qilish")
async def cancel_handler(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Buyurtma bekor qilindi.", reply_markup=menu_keyboard)


@dp.message(F.text == "🛒 Buyurtma berish")
async def order_start(message: types.Message, state: FSMContext):
    await state.set_state(OrderStates.service)
    await message.answer("Qaysi xizmatga buyurtma bermoqchisiz?", reply_markup=service_keyboard)


@dp.message(OrderStates.service)
async def order_service(message: types.Message, state: FSMContext):
    await state.update_data(service=message.text)
    await state.set_state(OrderStates.details)
    await message.answer(
        "Loyiha haqida qisqacha yozing (muddat, dizayn yoki talablar):",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="❌ Bekor qilish")]], resize_keyboard=True
        ),
    )


@dp.message(OrderStates.details)
async def order_details(message: types.Message, state: FSMContext):
    await state.update_data(details=message.text)
    await state.set_state(OrderStates.phone)
    await message.answer(
        "Bog‘lanish uchun telefon raqamingizni yuboring yoki yozing:",
        reply_markup=phone_keyboard,
    )


@dp.message(OrderStates.phone)
async def order_phone(message: types.Message, state: FSMContext, bot: Bot):
    phone = message.contact.phone_number if message.contact else message.text
    data = await state.get_data()
    await state.clear()

    user = message.from_user
    username = f"@{user.username}" if user.username else "yo‘q"

    admin_text = (
        "🆕 <b>Yangi buyurtma!</b>\n\n"
        f"👤 Mijoz: {user.full_name} ({username})\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"🛠 Xizmat: {data.get('service')}\n"
        f"📝 Izoh: {data.get('details')}\n"
        f"📞 Tel: {phone}"
    )

    try:
        await bot.send_message(ADMIN_ID, admin_text, parse_mode="HTML")
    except Exception as e:
        await message.answer(f"Adminga yuborishda xato: {e}")

    await message.answer(
        "✅ Buyurtmangiz qabul qilindi! Tez orada aloqaga chiqamiz.",
        reply_markup=menu_keyboard,
    )


@dp.message(F.text == "🌐 Xizmatlar")
async def services_handler(message: types.Message):
    await message.answer(
        "Bizning xizmatlar:\n\n"
        "• Veb-sayt yaratish\n"
        "• Telegram bot yaratish\n"
        "• Logo va dizayn\n"
        "• AI video tayyorlash"
    )


@dp.message(F.text == "💼 Portfolio")
async def portfolio_handler(message: types.Message):
    await message.answer(
        "Ishlarimizni ko‘rish uchun Instagram sahifamizga o‘ting:\n"
        "https://instagram.com/website_uzs_"
    )


@dp.message(F.text == "📞 Aloqa")
async def contact_handler(message: types.Message):
    await message.answer(
        "Bog‘lanish uchun:\n"
        "Instagram: @website_uzs_\n"
        "Buyurtma berish uchun menyudan «🛒 Buyurtma berish» tugmasini bosing."
    )


@dp.message(F.text == "ℹ️ Haqida")
async def about_handler(message: types.Message):
    await message.answer(
        "Bu @website_uzs_ rasmiy boti. Zamonaviy veb-sayt va Telegram botlar buyurtma qilishingiz mumkin."
    )


@dp.message()
async def fallback_handler(message: types.Message):
    await message.answer("Kerakli bo‘limni menyudan tanlang 👇", reply_markup=menu_keyboard)


async def main():
    bot = Bot(token=TOKEN)
    await dp.start_polling(bot)
import os
from aiohttp import web


async def handle_health(request):
    return web.Response(text="OK")


async def start_server():
    app = web.Application()
    app.router.add_get("/", handle_health)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()


async def run_both():
    await asyncio.gather(main(), start_server())


if __name__ == "__main__":
    asyncio.run(run_both())

