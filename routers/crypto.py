import httpx
from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/crypto", tags=["crypto"])

# Simple in-memory cache
cache = {
    "data": None,
    "last_fetched": datetime.min
}
CACHE_DURATION = timedelta(seconds=60) # Cache for 60 seconds

COINS = ["bitcoin", "ethereum", "tether", "binancecoin", "solana"]
URL = f"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids={','.join(COINS)}&order=market_cap_desc&per_page=10&page=1&sparkline=true"

@router.get("/prices")
async def get_crypto_prices():
    now = datetime.now()
    if cache["data"] and (now - cache["last_fetched"]) < CACHE_DURATION:
        return cache["data"]

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(URL)
            response.raise_for_status()
            data = response.json()
            
            # Process data nicely for frontend
            formatted_data = []
            for coin in data:
                formatted_data.append({
                    "id": coin["id"],
                    "name": coin["name"],
                    "symbol": coin["symbol"].upper(),
                    "current_price": coin["current_price"],
                    "price_change_percentage_24h": coin["price_change_percentage_24h"],
                    "market_cap": coin["market_cap"],
                    "image": coin["image"],
                    "sparkline": coin.get("sparkline_in_7d", {}).get("price", [])
                })
            
            cache["data"] = formatted_data
            cache["last_fetched"] = now
            return formatted_data
    except Exception as e:
        print(f"Error fetching crypto data: {e}")
        # Return cached data if available even if expired, otherwise error
        if cache["data"]:
            return cache["data"]
        raise HTTPException(status_code=503, detail="Unable to fetch crypto data")
