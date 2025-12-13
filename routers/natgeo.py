from fastapi import APIRouter, HTTPException
import httpx
from deep_translator import GoogleTranslator
import asyncio

router = APIRouter(prefix="/api/natgeo", tags=["natgeo"])

from bs4 import BeautifulSoup

# Official Page to Scrape
NATGEO_PAGE_URL = "https://www.nationalgeographic.com/photography/photo-of-the-day/"

@router.get("/today")
async def get_natgeo_photo():
    try:
        # Use a real user agent to avoid being blocked
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        async with httpx.AsyncClient(timeout=10, headers=headers) as client:
            response = await client.get(NATGEO_PAGE_URL, follow_redirects=True)
            if response.status_code != 200:
                raise Exception(f"Failed to load page: {response.status_code}")
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Extract Metadata
            og_image = soup.find("meta", property="og:image")
            og_title = soup.find("meta", property="og:title") or soup.find("title")
            og_desc = soup.find("meta", property="og:description")
            
            img_url = og_image["content"] if og_image else None
            title = og_title["content"] if og_image and og_title.has_attr("content") else (og_title.text if og_title else "NatGeo Photo")
            description_en = og_desc["content"] if og_desc else "No description available."

            if not img_url:
                 # Try finding JSONLD or other image tags if meta fails
                 raise Exception("Could not find image on page")

            # Clean content
            title = title.replace(" | Nat Geo Photo of the Day", "").replace(" | National Geographic", "")

            # Translate to Persian
            try:
                translator = GoogleTranslator(source='auto', target='fa')
                description_fa = await asyncio.to_thread(translator.translate, description_en)
            except Exception as trans_e:
                print(f"Translation Error: {trans_e}")
                description_fa = "خطا در ترجمه متن."

            return {
                "title": title,
                "image_url": img_url,
                "description_en": description_en,
                "description_fa": description_fa
            }

    except Exception as e:
        print(f"NatGeo Scraper Error: {e}")
        # Fallback Data
        return {
            "title": "Fallback: Nature's Beauty (Scraper Error)",
            "image_url": "https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05",
            "description_en": f"Could not fetch today's photo from NatGeo. Error: {str(e)}",
            "description_fa": f"خطا در دریافت تصویر. {str(e)}"
        }
