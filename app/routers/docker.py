from fastapi import APIRouter, Depends, HTTPException
import subprocess
import json
from app.utils.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/docker", tags=["Docker"])


@router.get("/containers")
def get_docker_containers(current_user: User = Depends(get_current_user)):
    """Получить информацию о запущенных докерах"""
    try:
        # Получаем список запущенных контейнеров
        result = subprocess.run(
            ["docker", "ps", "--format", "{{json .}}"],
            capture_output=True, text=True, check=True
        )
        
        containers = []
        if result.stdout.strip():
            for line in result.stdout.strip().split('\n'):
                if line:
                    try:
                        container_info = json.loads(line)
                        containers.append({
                            "id": container_info.get("ID", "")[:12],
                            "name": container_info.get("Names", ""),
                            "image": container_info.get("Image", ""),
                            "status": container_info.get("Status", ""),
                            "ports": container_info.get("Ports", ""),
                            "created": container_info.get("CreatedAt", "")
                        })
                    except json.JSONDecodeError:
                        continue
        
        return {
            "count": len(containers),
            "containers": containers
        }
    
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get Docker containers: {e.stderr}"
        )
    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Docker command not found. Make sure Docker is installed."
        )


@router.get("/containers/{container_id}/logs")
def get_container_logs(container_id: str, current_user: User = Depends(get_current_user)):
    """Получить логи конкретного контейнера"""
    try:
        result = subprocess.run(
            ["docker", "logs", "--tail", "100", container_id],
            capture_output=True, text=True
        )
        
        return {
            "container_id": container_id,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
    
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get container logs: {e.stderr}"
        )
    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Docker command not found. Make sure Docker is installed."
        )


@router.get("/images")
def get_docker_images(current_user: User = Depends(get_current_user)):
    """Получить список Docker образов"""
    try:
        result = subprocess.run(
            ["docker", "images", "--format", "{{json .}}"],
            capture_output=True, text=True, check=True
        )
        
        images = []
        if result.stdout.strip():
            for line in result.stdout.strip().split('\n'):
                if line:
                    try:
                        image_info = json.loads(line)
                        images.append({
                            "repository": image_info.get("Repository", ""),
                            "tag": image_info.get("Tag", ""),
                            "id": image_info.get("ID", ""),
                            "size": image_info.get("Size", ""),
                            "created": image_info.get("CreatedAt", "")
                        })
                    except json.JSONDecodeError:
                        continue
        
        return {
            "count": len(images),
            "images": images
        }
    
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get Docker images: {e.stderr}"
        )
    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Docker command not found. Make sure Docker is installed."
        )
