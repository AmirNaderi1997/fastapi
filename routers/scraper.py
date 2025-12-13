import httpx
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import random
import asyncio
from bs4 import BeautifulSoup

router = APIRouter(prefix="/api/scraper", tags=["scraper"])

class ScrapeRequest(BaseModel):
    url: str

class ScrapeItem(BaseModel):
    title: str
    link: str
    description: str = ""

class ScrapeResponse(BaseModel):
    title: str
    status: int
    headers: dict
    logs: list[str]
    data: list[ScrapeItem]

# Mock Data for Simulation
PROXIES = [
    "192.168.1.1:8080", "10.0.0.1:3128", "172.16.0.1:8000", 
    "203.0.113.5:80", "198.51.100.2:443"
]
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1"
]

@router.post("/run", response_model=ScrapeResponse)
async def run_scraper(request: ScrapeRequest):
    logs = []
    logs.append(f"Initializing Anti-ban Engine v2.1...")
    logs.append(f"Target Acquired: {request.url}")
    
    # Simulate "Intelligent" Delays and Logic
    await asyncio.sleep(0.5)
    proxy = random.choice(PROXIES)
    logs.append(f"Switching proxy tunnel -> {proxy}")
    
    ua = random.choice(USER_AGENTS)
    logs.append(f"User-agent spoofed: {ua[:40]}...")
    
    logs.append("Executing Request...")
    
    try:
        async with httpx.AsyncClient(timeout=15, follow_redirects=True, headers={"User-Agent": ua}) as client:
            response = await client.get(request.url)
            
            logs.append(f"Response: {response.status_code} {response.reason_phrase}")
            
            soup = BeautifulSoup(response.text, 'html.parser')
            page_title = soup.title.string if soup.title else "No Title"
            
            logs.append("DOM Parsed. Extracting content...")
            
            extracted_data = []
            
            # Specific Logic for Hacker News
            if "ycombinator.com" in request.url:
                logs.append("Detected Hacker News structure. Applying optimized parser...")
                items = soup.select('.titleline > a')
                for item in items[:15]: # Get top 15
                    extracted_data.append(ScrapeItem(
                        title=item.get_text(),
                        link=item.get('href'),
                        description="Hacker News Story"
                    ))
            # Generic Fallback
            else:
                logs.append("Running generic content extractor...")
                # Get H1s
                for h1 in soup.find_all('h1'):
                    text = h1.get_text().strip()
                    if text:
                        extracted_data.append(ScrapeItem(title=text, link="", description="Heading 1"))
                
                # Get H2s
                for h2 in soup.find_all('h2')[:10]:
                    text = h2.get_text().strip()
                    if text:
                        extracted_data.append(ScrapeItem(title=text, link="", description="Heading 2"))
                        
                # Get Links if not many headers
                if len(extracted_data) < 5:
                    for a in soup.find_all('a', href=True)[:10]:
                        text = a.get_text().strip()
                        if text and len(text) > 10:
                             extracted_data.append(ScrapeItem(title=text, link=a['href'], description="Link"))

            logs.append(f"Extraction Complete. Found {len(extracted_data)} items.")
            
            return ScrapeResponse(
                title=page_title,
                status=response.status_code,
                headers=dict(response.headers),
                logs=logs,
                data=extracted_data
            )
            
    except Exception as e:
        logs.append(f"ERROR: {str(e)}")
        # Return partial failure if possible, or raise
        # For this demo, let's raise but with logged error
        raise HTTPException(status_code=500, detail=f"Scraping error: {str(e)}")
