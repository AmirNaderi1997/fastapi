from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from database import create_db_and_tables
from contextlib import asynccontextmanager
import asyncio

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    # Start Bot Polling in Background
    from routers.bot import start_bot_polling
    asyncio.create_task(start_bot_polling())
    yield

app = FastAPI(lifespan=lifespan, title="My Portfolio")

app.mount("/static", StaticFiles(directory="static"), name="static")

from routers import pages, auth, comments, crypto, scraper, monitor, bot, nasa
app.include_router(pages.router)
app.include_router(auth.router)
app.include_router(comments.router)
app.include_router(crypto.router)
app.include_router(scraper.router)
app.include_router(monitor.router)
app.include_router(bot.router)
app.include_router(nasa.router)
