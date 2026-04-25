from pydantic import BaseModel, Field
from typing import Optional


class MenuItemBase(BaseModel):
    icon: str = Field(..., description="Название иконки Lucide")
    title: str = Field(..., description="Заголовок кнопки")
    description: Optional[str] = Field(None, description="Описание кнопки")
    order: int = Field(..., description="Очередность отображения")
    url: str = Field(..., description="Ссылка на подраздел")


class MenuItemCreate(MenuItemBase):
    pass


class MenuItemUpdate(BaseModel):
    icon: Optional[str] = Field(None, description="Название иконки Lucide")
    title: Optional[str] = Field(None, description="Заголовок кнопки")
    description: Optional[str] = Field(None, description="Описание кнопки")
    order: Optional[int] = Field(None, description="Очередность отображения")
    url: Optional[str] = Field(None, description="Ссылка на подраздел")
    is_active: Optional[bool] = Field(None, description="Активен ли пункт меню")


class MenuItemResponse(MenuItemBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True
