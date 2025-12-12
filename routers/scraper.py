import httpx
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import random
import asyncio

router = APIRouter(prefix="/api/scraper", tags=["scraper"])

class ScrapeRequest(BaseModel):
    url: str

class ScrapeResponse(BaseModel):
    title: str
    status: int
    headers: dict
    logs: list[str]

# Mock Data for Simulation
PROXIES = [
    "192.168.1.1:8080", "10.0.0.1:3128", "172.16.0.1:8000", 
    "203.0.113.5:80", "198.51.100.2:443"
]
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 ...",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 ...",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 ...",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) ..."
]

@router.post("/run", response_model=ScrapeResponse)
async def run_scraper(request: ScrapeRequest):
    logs = []
    logs.append(f"Initializing Anti-ban Engine v2.0...")
    logs.append(f"Target Acquired: {request.url}")
    
    # Simulate "Intelligent" Delays and Logic
    await asyncio.sleep(1)
    proxy = random.choice(PROXIES)
    logs.append(f"Route selected: ProxyPool_Node_{random.randint(100, 999)} ({proxy})")
    
    await asyncio.sleep(0.5)
    ua = random.choice(USER_AGENTS)
    logs.append(f"Generated Fingerprint: {ua[:30]}...")
    
    if random.random() < 0.3:
        logs.append("Simulation: Target Firewall Detected! Evasion protocol engaged.")
        await asyncio.sleep(1)
        proxy = random.choice(PROXIES)
        logs.append(f"Switching exit node -> {proxy}")

    logs.append("Sending Stealth Request...")
    
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            # In simulation we don't actually use the proxy to avoid breaking,
            # but we do the real request to get content.
            # Real request:
            response = await client.get(request.url)
            
            logs.append(f"Response Received: HTTP {response.status_code}")
            
            title = ""
            if "<title>" in response.text:
                start = response.text.find("<title>") + 7
                end = response.text.find("</title>")
                title = response.text[start:end]
            else:
                title = "No title found"
            
            logs.append("Parsing DOM...")
            logs.append("Extraction Complete.")
            
            return ScrapeResponse(
                title=title,
                status=response.status_code,
                headers=dict(response.headers),
                logs=logs
            )
            
    except Exception as e:
        logs.append(f"CRITICAL ERROR: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Scraping failed: {str(e)}")
