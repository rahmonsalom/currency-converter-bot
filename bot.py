from aiogram import Bot, Dispatcher, Router, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton

from config import BOT_TOKEN, WEB_APP_URL, ADMIN_ID
from database import add_user
 
router = Router()

@router.message(CommandStart())
async def command_start_handler(message: Message):
    # 1. Bazaga saqlash
    await add_user(message.from_user.id, message.from_user.full_name)

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📱 Valyuta App", web_app=WebAppInfo(url=f"{WEB_APP_URL}"))]
    ])
    
    await message.answer(
        f"Salom, {html.bold(message.from_user.full_name)}!",
        reply_markup=kb
    )

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
dp.include_router(router)

@router.message(lambda msg: msg.text == "/admin")
async def admin_handler(message: Message):
    # Solishtirish endi configdagi raqam bilan bo'ladi
    if message.from_user.id != ADMIN_ID:
        await message.answer("Siz admin emassiz! ❌")
        return

    admin_url = f"{WEB_APP_URL}/static/admin.html"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔒 Admin Panelni Ochish", web_app=WebAppInfo(url=admin_url))]
    ])
    await message.answer("Xush kelibsiz, xo'jayin! 🕵️‍♂️", reply_markup=kb)