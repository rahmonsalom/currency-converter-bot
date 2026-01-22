import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from database import create_table, get_stats, get_all_users
from bot import bot, dp
from exchange import get_rate, get_all_currencies

class ConvertRequest(BaseModel):
    amount: float
    from_currency: str
    to_currency: str

class BroadcastRequest(BaseModel):
    message: str
    admin_secret: str 

@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.info("📁 Baza yaratilmoqda...")
    await create_table()
    
    logging.info("🚀 Server va Bot ishga tushmoqda...")
    # Timeoutni oshiramiz (internet sekin bo'lsa uzilmasligi uchun)
    bot_task = asyncio.create_task(dp.start_polling(bot, polling_timeout=60))
    yield
    logging.info("🛑 To'xtatilmoqda...")
    await bot.session.close()
    bot_task.cancel()

app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get('/')
async def read_root():
    return FileResponse('static/index.html')

@app.post('/api/convert')
async def convert_currency(data: ConvertRequest):
    amount = data.amount
    ccy_from = data.from_currency
    ccy_to = data.to_currency

    # 1. Agar valyutalar bir xil bo'lsa
    if ccy_from == ccy_to:
        return {"result": f"{amount:,.2f}"}

    # 2. Chet el valyutasidan -> SO'MGA (USD -> UZS)
    if ccy_to == "UZS":
        rate = await get_rate(ccy_from)
        result = amount * rate if rate else 0

    # 3. SO'MDAN -> Chet el valyutasiga (UZS -> USD)
    elif ccy_from == "UZS":
        rate = await get_rate(ccy_to)
        result = amount / rate if rate else 0

    # 4. KROSS KURS (Masalan: EUR -> USD)
    # Mantiq: EUR -> UZS -> USD ga o'giramiz
    else:
        rate_from = await get_rate(ccy_from) # EUR kursi
        rate_to = await get_rate(ccy_to)     # USD kursi
        
        if rate_from and rate_to:
            # Avval so'mga o'giramiz, keyin ikkinchi valyutaga bo'lamiz
            uzs_amount = amount * rate_from
            result = uzs_amount / rate_to
        else:
            return {"error": "Valyuta kursi topilmadi"}

    return {"result": f"{result:,.2f}"}

@app.get("/api/stats")
async def api_stats():
    count = await get_stats()
    return {"users_count": count}

@app.get("/api/currencies")
async def get_currencies_list():
    currencies = await get_all_currencies()
    return currencies

@app.post("/api/broadcast")
async def api_broadcast(data: BroadcastRequest):
    if data.admin_secret != "super_parol_123":
        return {"ok": False, "error": "Parol xato!"}

    users = await get_all_users()
    count = 0
    
    for user_id in users:
        try:
            await bot.send_message(chat_id=user_id, text=f"📢 <b>Admin Xabari:</b>\n\n{data.message}")
            count += 1
            await asyncio.sleep(0.05) 
        except Exception:
            pass 

    return {"ok": True, "sent_count": count}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)