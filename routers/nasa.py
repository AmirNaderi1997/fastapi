from fastapi import APIRouter, HTTPException
import httpx

router = APIRouter(prefix="/api/nasa", tags=["nasa"])

API_KEY = "yJJl7B3AhpfJbldcrtBvnvW9ZdAgHQtw67MK72cL"
NASA_URL = "https://api.nasa.gov/planetary/apod"

@router.get("/apod")
async def get_apod():
    params = {"api_key": API_KEY}
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(NASA_URL, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=f"NASA API Error: {e.response.text}")
        except Exception as e:
             raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
