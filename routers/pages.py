from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from routers.auth import get_current_user_from_cookie

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", name="home")
async def read_home(request: Request, user: str = Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("home.html", {"request": request, "page_title": "My Portfolio", "user": user})

@router.get("/projects", name="projects")
async def read_projects(request: Request, user: str = Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("projects.html", {"request": request, "page_title": "Projects", "user": user})

@router.get("/contact", name="contact")
async def read_contact(request: Request, user: str = Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("contact.html", {"request": request, "page_title": "Contact Me", "user": user})

@router.get("/projects/crypto", name="crypto_dashboard")
async def read_crypto_dashboard(request: Request, user: str = Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("crypto_dashboard.html", {"request": request, "page_title": "Crypto Dashboard", "user": user})

@router.get("/projects/scraper", name="scraper_dashboard")
async def read_scraper_dashboard(request: Request, user: str = Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("scraper_dashboard.html", {"request": request, "page_title": "Anti-ban Scraper", "user": user})

@router.get("/projects/monitor", name="monitor_dashboard")
async def read_monitor_dashboard(request: Request, user: str = Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("monitor_dashboard.html", {"request": request, "page_title": "Server Monitor", "user": user})

@router.get("/projects/bot", name="bot_dashboard")
async def read_bot_dashboard(request: Request, user: str = Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("bot_dashboard.html", {"request": request, "page_title": "Telegram Bot", "user": user})

@router.get("/projects/nasa", name="nasa_dashboard")
async def read_nasa_dashboard(request: Request, user: str = Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("nasa_dashboard.html", {"request": request, "page_title": "NASA APOD", "user": user})
