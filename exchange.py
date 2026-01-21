import aiohttp
import asyncio

# Kesh uchun oddiy o'zgaruvchilar
CACHED_RATES = None
LAST_FETCH_TIME = 0
CACHE_DURATION = 3600  # 1 soat davomida eskisini ishlatish

async def get_exchange_data():
    """Barcha valyutalarni olib keladi va keshlaydi"""
    global CACHED_RATES, LAST_FETCH_TIME
    
    current_time = asyncio.get_running_loop().time()
    
    # Agar kesh mavjud bo'lsa va vaqti o'tmagan bo'lsa, o'shani qaytar
    if CACHED_RATES and (current_time - LAST_FETCH_TIME < CACHE_DURATION):
        return CACHED_RATES

    url = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/"
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    # Ro'yxatni lug'atga (dict) o'giramiz qidirish tez bo'lishi uchun
                    # Masalan: {"USD": 12400.00, "EUR": 13500.00}
                    CACHED_RATES = {item['Ccy']: float(item['Rate']) for item in data}
                    LAST_FETCH_TIME = current_time
                    return CACHED_RATES
        except Exception as e:
            print(f"API xatosi: {e}")
            return CACHED_RATES # Xato bo'lsa eski keshni qaytarib turamiz

    return None

async def get_rate(currency_code):
    rates = await get_exchange_data()
    if rates and currency_code in rates:
        return rates[currency_code]
    return None

# Test qilish uchun
if __name__ == "__main__":
    async def test():
        print(await get_rate("USD"))
    asyncio.run(test())