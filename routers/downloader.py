from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import asyncio
import os
import yt_dlp
from datetime import datetime

router = APIRouter(prefix="/api/downloader", tags=["downloader"])

UPLOAD_DIR = "static/uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

class DownloadRequest(BaseModel):
    url: str

def _download_sync(url: str):
    timestamp = int(datetime.now().timestamp())
    # Use id instead of title for safer filenames
    out_tmpl = os.path.join(UPLOAD_DIR, f"video_{timestamp}_%(id)s.%(ext)s")
    
    ydl_opts = {
        'format': 'best[ext=mp4]/best',
        'outtmpl': out_tmpl,
        'noplaylist': True,
        'max_filesize': 50 * 1024 * 1024, # 50MB limit
        'restrictfilenames': True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        return filename, info.get('title', 'Video')

@router.post("/process")
async def process_download(request: DownloadRequest):
    try:
        if "youtube.com" not in request.url and "youtu.be" not in request.url:
             raise HTTPException(status_code=400, detail="Invalid YouTube URL")
             
        filename, title = await asyncio.to_thread(_download_sync, request.url)
        
        if os.path.exists(filename):
            basename = os.path.basename(filename)
            return {
                "status": "ok", 
                "download_url": f"/static/uploads/{basename}", 
                "title": title
            }
        else:
            raise HTTPException(status_code=500, detail="Download failed (file not found)")
            
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
