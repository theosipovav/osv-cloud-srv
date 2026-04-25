from fastapi import APIRouter, Depends, HTTPException, Query
import subprocess
from app.utils.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/logs", tags=["Server Logs"])


@router.get("/system")
def get_system_logs(
    lines: int = Query(default=100, ge=1, le=1000),
    current_user: User = Depends(get_current_user)
):
    """Получить журнал логов сервера (journalctl)"""
    try:
        result = subprocess.run(
            ["journalctl", "--no-pager", "-n", str(lines)],
            capture_output=True, text=True
        )
        
        return {
            "logs": result.stdout,
            "lines_returned": len(result.stdout.split('\n'))
        }
    
    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="journalctl not found. Make sure systemd is installed."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get system logs: {str(e)}"
        )


@router.get("/system/errors")
def get_system_error_logs(
    lines: int = Query(default=100, ge=1, le=1000),
    current_user: User = Depends(get_current_user)
):
    """Получить только ошибки из журнала логов"""
    try:
        result = subprocess.run(
            ["journalctl", "--no-pager", "-p", "err", "-n", str(lines)],
            capture_output=True, text=True
        )
        
        return {
            "logs": result.stdout,
            "lines_returned": len(result.stdout.split('\n'))
        }
    
    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="journalctl not found. Make sure systemd is installed."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get error logs: {str(e)}"
        )


@router.get("/docker/{container_name}")
def get_docker_container_logs(
    container_name: str,
    lines: int = Query(default=100, ge=1, le=1000),
    current_user: User = Depends(get_current_user)
):
    """Получить логи конкретного Docker контейнера"""
    try:
        result = subprocess.run(
            ["docker", "logs", "--tail", str(lines), container_name],
            capture_output=True, text=True
        )
        
        return {
            "container": container_name,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "lines_returned": len(result.stdout.split('\n')) + len(result.stderr.split('\n'))
        }
    
    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Docker command not found. Make sure Docker is installed."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get container logs: {str(e)}"
        )


@router.get("/auth")
def get_auth_logs(
    lines: int = Query(default=100, ge=1, le=1000),
    current_user: User = Depends(get_current_user)
):
    """Получить логи аутентификации (auth.log)"""
    try:
        result = subprocess.run(
            ["tail", "-n", str(lines), "/var/log/auth.log"],
            capture_output=True, text=True
        )
        
        return {
            "logs": result.stdout,
            "lines_returned": len(result.stdout.split('\n'))
        }
    
    except FileNotFoundError:
        # Для Debian может быть syslog вместо auth.log
        try:
            result = subprocess.run(
                ["tail", "-n", str(lines), "/var/log/syslog"],
                capture_output=True, text=True
            )
            
            return {
                "logs": result.stdout,
                "lines_returned": len(result.stdout.split('\n')),
                "note": "auth.log not found, showing syslog instead"
            }
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to get auth logs: {str(e)}"
            )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get auth logs: {str(e)}"
        )
