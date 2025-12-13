from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", name="home")
async def read_home(request: Request):
    return templates.TemplateResponse("home.html", {"request": request, "page_title": "My Portfolio", "user": None})

@router.get("/projects", name="projects")
async def read_projects(request: Request):
    return templates.TemplateResponse("projects.html", {"request": request, "page_title": "Projects", "user": None})

@router.get("/contact", name="contact")
async def read_contact(request: Request):
    return templates.TemplateResponse("contact.html", {"request": request, "page_title": "Contact Me", "user": None})

@router.get("/projects/crypto", name="crypto_dashboard")
async def read_crypto_dashboard(request: Request):
    return templates.TemplateResponse("crypto_dashboard.html", {"request": request, "page_title": "Crypto Dashboard", "user": None})

@router.get("/projects/scraper", name="scraper_dashboard")
async def read_scraper_dashboard(request: Request):
    return templates.TemplateResponse("scraper_dashboard.html", {"request": request, "page_title": "Anti-ban Scraper", "user": None})

@router.get("/projects/monitor", name="monitor_dashboard")
async def read_monitor_dashboard(request: Request):
    return templates.TemplateResponse("monitor_dashboard.html", {"request": request, "page_title": "Server Monitor", "user": None})

@router.get("/projects/downloader", name="downloader_dashboard")
async def projects_downloader(request: Request):
    return templates.TemplateResponse("downloader.html", {"request": request, "page_title": "YouTube Downloader", "user": None})


@router.get("/projects/game", name="game_dashboard")
async def read_game_dashboard(request: Request):
    return templates.TemplateResponse("game_dashboard.html", {"request": request, "page_title": "Multiplayer Puzzle", "user": None})

@router.get("/projects/natgeo", name="natgeo_dashboard")
async def read_natgeo_dashboard(request: Request):
    return templates.TemplateResponse("natgeo_dashboard.html", {"request": request, "page_title": "NatGeo Picture", "user": None})


