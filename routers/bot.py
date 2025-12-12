from fastapi import APIRouter
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import asyncio
import os
import aiofiles
from datetime import datetime

router = APIRouter(prefix="/api/bot", tags=["bot"])

TOKEN = "8527351233:AAEBf_W_g2WsUkVQ0uKdJRpqXy5tRapgYu8"
bot = Bot(token=TOKEN)
dp = Dispatcher()

UPLOAD_DIR = "static/uploads"
bot_status = {"online": False, "last_active": None, "username": None}

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Hello! Send me any file or photo, and I will save it to the server's file manager.")

@dp.message(F.document)
async def handle_document(message: types.Message):
    file_id = message.document.file_id
    file_name = message.document.file_name or f"doc_{file_id}.bin"
    file = await bot.get_file(file_id)
    file_path = file.file_path
    
    # Download
    destination = os.path.join(UPLOAD_DIR, file_name)
    await bot.download_file(file_path, destination)
    await message.answer(f"File saved as: {file_name}")

@dp.message(F.photo)
async def handle_photo(message: types.Message):
    # Get highest res photo
    photo = message.photo[-1]
    file_id = photo.file_id
    file_name = f"photo_{file_id}.jpg"
    file = await bot.get_file(file_id)
    file_path = file.file_path
    
    destination = os.path.join(UPLOAD_DIR, file_name)
    await bot.download_file(file_path, destination)
    await message.answer(f"Photo saved as: {file_name}")

# Background Task
async def start_bot_polling():
    global bot_status
    try:
        bot_info = await bot.get_me()
        bot_status["username"] = bot_info.username
        bot_status["online"] = True
        bot_status["last_active"] = datetime.now()
        print(f"Bot started: @{bot_info.username}")
        await dp.start_polling(bot)
    except Exception as e:
        print(f"Bot Error: {e}")
        bot_status["online"] = False

@router.get("/status")
async def get_bot_status():
    return bot_status

@router.get("/files")
async def list_files():
    files = []
    if os.path.exists(UPLOAD_DIR):
        for f in os.listdir(UPLOAD_DIR):
            path = os.path.join(UPLOAD_DIR, f)
            if os.path.isfile(path):
                stat = os.stat(path)
                files.append({
                    "name": f,
                    "size": stat.st_size,
                    "created": datetime.fromtimestamp(stat.st_ctime),
                    "url": f"/static/uploads/{f}"
                })
    return sorted(files, key=lambda x: x["created"], reverse=True)

@router.delete("/files/{filename}")
async def delete_file(filename: str):
    path = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(path):
        os.remove(path)
        return {"status": "deleted"}
    return {"status": "not found"}
