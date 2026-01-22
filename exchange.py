import aiohttp
import asyncio

CACHED_DATA = None
LAST_FETCH_TIME = 0
CACHE_DURATION = 3600

# --- BAYROQLAR XARITASI (O'zimiz qo'lda yozdik) ---
FLAGS = {
    "AED": "🇦🇪", "AFN": "🇦🇫", "AMD": "🇦🇲", "ARS": "🇦🇷", "AUD": "🇦🇺", 
    "AZN": "🇦🇿", "BDT": "🇧🇩", "BGN": "🇧🇬", "BHD": "🇧🇭", "BND": "🇧🇳", 
    "BRL": "🇧🇷", "BYN": "🇧🇾", "CAD": "🇨🇦", "CHF": "🇨🇭", "CNY": "🇨🇳", 
    "CUP": "🇨🇺", "CZK": "🇨🇿", "DKK": "🇩🇰", "DZD": "🇩🇿", "EGP": "🇪🇬", 
    "EUR": "🇪🇺", "GBP": "🇬🇧", "GEL": "🇬🇪", "HKD": "🇭🇰", "HUF": "🇭🇺", 
    "IDR": "🇮🇩", "ILS": "🇮🇱", "INR": "🇮🇳", "IRR": "🇮🇷", "ISK": "🇮🇸", 
    "IQD": "🇮🇶", "JOD": "🇯🇴", "JPY": "🇯🇵", "KGS": "🇰🇬", "KHR": "🇰🇭", 
    "KRW": "🇰🇷", "LAK": "🇱🇦", "KZT": "🇰🇿", "KWD": "🇰🇼", "LBP": "🇱🇧", 
    "LYD": "🇱🇾", "MAD": "🇲🇦", "MDL": "🇲🇩", "MMK": "🇲🇲", "MNT": "🇲🇳", 
    "MYR": "🇲🇾", "NOK": "🇳🇴", "MXN": "🇲🇽", "NZD": "🇳🇿", "OMR": "🇴🇲", 
    "PHP": "🇵🇭", "PKR": "🇵🇰", "PLN": "🇵🇱", "QAR": "🇶🇦", "RON": "🇷🇴", 
    "RSD": "🇷🇸", "RUB": "🇷🇺", "SAR": "🇸🇦", "SDG": "🇸🇩", "SEK": "🇸🇪", 
    "SGD": "🇸🇬", "SYP": "🇸🇾", "THB": "🇹🇭", "TJS": "🇹🇯", "TMT": "🇹🇲", 
    "TND": "🇹🇳", "TRY": "🇹🇷", "UAH": "🇺🇦", "USD": "🇺🇸", "UYU": "🇺🇾", 
    "UZS": "🇺🇿", "VES": "🇻🇪", "VND": "🇻🇳", "YER": "🇾🇪", "ZAR": "🇿🇦", 
    }



async def get_exchange_data():
    global CACHED_DATA, LAST_FETCH_TIME
    current_time = asyncio.get_running_loop().time()
    
    if CACHED_DATA and (current_time - LAST_FETCH_TIME < CACHE_DURATION):
        return CACHED_DATA

    url = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/"
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    raw_data = await response.json()
                    
                    CACHED_DATA = {}
                    for item in raw_data:
                        code = item['Ccy']
                        # Agar bizning ro'yxatda bayroq bo'lsa o'shani olamiz,
                        # bo'lmasa umumiy '🏳️' bayrog'ini qo'yamiz.
                        flag = FLAGS.get(code, "🏳️") 
                        
                        CACHED_DATA[code] = {
                            "rate": float(item['Rate']),
                            "name": item['CcyNm_UZ'],
                            "flag": flag  # <--- YANGI MAYDON
                        }
                        
                    LAST_FETCH_TIME = current_time
                    return CACHED_DATA
        except Exception as e:
            print(f"API xatosi: {e}")
            return CACHED_DATA

    return None

async def get_rate(currency_code):
    data = await get_exchange_data()
    if data and currency_code in data:
        return data[currency_code]['rate']
    return None

async def get_all_currencies():
    data = await get_exchange_data()
    if not data:
        return []
    
    # Endi frontendga bayroqni ham yuboramiz
    return [{"code": code, "name": info["name"], "flag": info["flag"]} for code, info in data.items()]