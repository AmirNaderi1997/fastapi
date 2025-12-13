from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from database import create_db_and_tables
from contextlib import asynccontextmanager
import asyncio

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    # Start Bot Polling in Background
    yield

app = FastAPI(lifespan=lifespan, title="My Portfolio")

from fastapi.responses import Response

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(content=b"", media_type="image/x-icon")

@app.get("/apple-touch-icon.png", include_in_schema=False)
async def apple_touch_icon():
    return Response(content=b"", media_type="image/png")

@app.get("/apple-touch-icon-precomposed.png", include_in_schema=False)
async def apple_touch_icon_precomposed():
    return Response(content=b"", media_type="image/png")

app.mount("/static", StaticFiles(directory="static"), name="static")

from routers import pages, comments, crypto, scraper, monitor, game, downloader, natgeo, nasa
app.include_router(pages.router)
app.include_router(comments.router)
app.include_router(crypto.router)
app.include_router(scraper.router)
app.include_router(monitor.router)
app.include_router(game.router)
app.include_router(downloader.router)
app.include_router(natgeo.router)
app.include_router(nasa.router)
