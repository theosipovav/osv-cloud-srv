from fastapi import APIRouter, Depends, HTTPException
import subprocess
import re
from app.utils.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/system", tags=["System Resources"])


@router.get("/resources")
def get_system_resources(current_user: User = Depends(get_current_user)):
    """Получить информацию о ресурсах ОС (CPU, RAM, Disk)"""
    
    # CPU информация
    try:
        cpu_result = subprocess.run(
            ["grep", "-c", "^processor", "/proc/cpuinfo"],
            capture_output=True, text=True, check=True
        )
        cpu_cores = int(cpu_result.stdout.strip())
        
        # Load average
        loadavg_result = subprocess.run(
            ["cat", "/proc/loadavg"],
            capture_output=True, text=True, check=True
        )
        load_avg = loadavg_result.stdout.strip().split()[:3]
    except Exception as e:
        cpu_cores = 0
        load_avg = ["0", "0", "0"]
    
    # RAM информация (используем free)
    try:
        free_result = subprocess.run(
            ["free", "-m"],
            capture_output=True, text=True, check=True
        )
        memory_lines = free_result.stdout.strip().split('\n')
        mem_info = {}
        for line in memory_lines:
            if line.startswith('Mem:'):
                parts = line.split()
                mem_info = {
                    "total_mb": int(parts[1]),
                    "used_mb": int(parts[2]),
                    "free_mb": int(parts[3]),
                    "available_mb": int(parts[6]) if len(parts) > 6 else int(parts[3])
                }
                break
    except Exception as e:
        mem_info = {"error": str(e)}
    
    # Disk информация
    try:
        disk_result = subprocess.run(
            ["df", "-h", "/"],
            capture_output=True, text=True, check=True
        )
        disk_lines = disk_result.stdout.strip().split('\n')
        if len(disk_lines) > 1:
            disk_parts = disk_lines[1].split()
            disk_info = {
                "filesystem": disk_parts[0],
                "size": disk_parts[1],
                "used": disk_parts[2],
                "available": disk_parts[3],
                "use_percent": disk_parts[4]
            }
        else:
            disk_info = {}
    except Exception as e:
        disk_info = {"error": str(e)}
    
    # Uptime
    try:
        uptime_result = subprocess.run(
            ["cat", "/proc/uptime"],
            capture_output=True, text=True, check=True
        )
        uptime_seconds = float(uptime_result.stdout.strip().split()[0])
        uptime_days = int(uptime_seconds / 86400)
        uptime_hours = int((uptime_seconds % 86400) / 3600)
        uptime_minutes = int((uptime_seconds % 3600) / 60)
        uptime_str = f"{uptime_days}d {uptime_hours}h {uptime_minutes}m"
    except Exception as e:
        uptime_str = "unknown"
    
    return {
        "cpu": {
            "cores": cpu_cores,
            "load_average": {
                "1min": load_avg[0],
                "5min": load_avg[1],
                "15min": load_avg[2]
            }
        },
        "memory": mem_info,
        "disk": disk_info,
        "uptime": uptime_str
    }
