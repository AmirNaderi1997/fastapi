from fastapi import APIRouter
import psutil
import time
from pydantic import BaseModel

router = APIRouter(prefix="/api/monitor", tags=["monitor"])

class SystemStats(BaseModel):
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    uptime_seconds: float

BOOT_TIME = psutil.boot_time()

@router.get("/stats", response_model=SystemStats)
async def get_system_stats():
    return SystemStats(
        cpu_percent=psutil.cpu_percent(interval=None),
        memory_percent=psutil.virtual_memory().percent,
        disk_percent=psutil.disk_usage('/').percent,
        uptime_seconds=time.time() - BOOT_TIME
    )
