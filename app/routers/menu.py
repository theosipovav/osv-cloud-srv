from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.models.menu_item import MenuItem
from app.models.user import get_db
from app.schemas.menu_item import MenuItemCreate, MenuItemResponse, MenuItemUpdate
from app.utils.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/menu", tags=["Menu Items"])


@router.get("", response_model=List[MenuItemResponse])
def get_menu_items(db: Session = Depends(get_db)):
    """Получить все пункты меню, отсортированные по очередности"""
    menu_items = db.query(MenuItem).filter(MenuItem.is_active == True).order_by(MenuItem.order).all()
    return menu_items


@router.get("/all", response_model=List[MenuItemResponse])
def get_all_menu_items(db: Session = Depends(get_db)):
    """Получить все пункты меню (включая неактивные)"""
    menu_items = db.query(MenuItem).order_by(MenuItem.order).all()
    return menu_items


@router.post("", response_model=MenuItemResponse, status_code=status.HTTP_201_CREATED)
def create_menu_item(
    menu_item_data: MenuItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Добавить новый пункт меню (требуется авторизация)"""
    new_menu_item = MenuItem(**menu_item_data.model_dump())
    db.add(new_menu_item)
    db.commit()
    db.refresh(new_menu_item)
    return new_menu_item


@router.get("/{item_id}", response_model=MenuItemResponse)
def get_menu_item(item_id: int, db: Session = Depends(get_db)):
    """Получить пункт меню по ID"""
    menu_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not menu_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )
    return menu_item


@router.put("/{item_id}", response_model=MenuItemResponse)
def update_menu_item(
    item_id: int,
    menu_item_data: MenuItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Обновить пункт меню (требуется авторизация)"""
    menu_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not menu_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )
    
    update_data = menu_item_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(menu_item, field, value)
    
    db.commit()
    db.refresh(menu_item)
    return menu_item


@router.delete("/{item_id}", response_model=dict)
def delete_menu_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Удалить пункт меню (требуется авторизация)"""
    menu_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not menu_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )
    
    db.delete(menu_item)
    db.commit()
    return {"message": "Menu item deleted successfully"}


@router.patch("/{item_id}/toggle", response_model=MenuItemResponse)
def toggle_menu_item_status(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Переключить статус активности пункта меню (требуется авторизация)"""
    menu_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not menu_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )
    
    menu_item.is_active = not menu_item.is_active
    db.commit()
    db.refresh(menu_item)
    return menu_item
