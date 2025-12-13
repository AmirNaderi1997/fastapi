from fastapi import APIRouter, HTTPException
import httpx
from deep_translator import GoogleTranslator
import asyncio

router = APIRouter(prefix="/api/nasa", tags=["nasa"])

NASA_API_KEY = "yJJl7B3AhpfJbldcrtBvnvW9ZdAgHQtw67MK72cL"
NASA_API_URL = "https://api.nasa.gov/planetary/apod"

@router.get("/today")
async def get_nasa_apod():
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(f"{NASA_API_URL}?api_key={NASA_API_KEY}")
            
            if response.status_code != 200:
                 # Fallback for demo if API limit reached or error
                 print(f"NASA API Error: {response.text}")
                 raise HTTPException(status_code=response.status_code, detail="NASA API Error")

            data = response.json()
            
            title = data.get("title", "NASA APOD")
            explanation_en = data.get("explanation", "No description.")
            media_type = data.get("media_type", "image")
            url = data.get("url")
            
            # Translate to Persian
            try:
                translator = GoogleTranslator(source='auto', target='fa')
                explanation_fa = await asyncio.to_thread(translator.translate, explanation_en)
            except Exception as trans_e:
                 print(f"NASA Translation Error: {trans_e}")
                 explanation_fa = "خطا در ترجمه متن."

            return {
                "title": title,
                "url": url,
                "media_type": media_type,
                "explanation_en": explanation_en,
                "explanation_fa": explanation_fa
            }

    except Exception as e:
        print(f"NASA Router Error: {e}")
        # Fallback Data
        return {
             "title": "Cosmic Fallback",
             "url": "https://apod.nasa.gov/apod/image/2312/Orion_Storms_1024.jpg",
             "media_type": "image",
             "explanation_en": f"Could not fetch today's picture. Error: {str(e)}",
             "explanation_fa": f"خطا در دریافت تصویر. {str(e)}"
        }
