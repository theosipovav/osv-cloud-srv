from sqlalchemy import Column, Integer, String, Text, Boolean
from sqlalchemy.orm import relationship
from app.models.user import Base


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True)
    icon = Column(String(50), nullable=False)  # Lucide icon name
    title = Column(String(100), nullable=False)  # Заголовок кнопки
    description = Column(Text, nullable=True)  # Описание кнопки
    order = Column(Integer, nullable=False, default=0)  # Очередность отображения
    url = Column(String(255), nullable=False)  # Ссылка
    is_active = Column(Boolean, default=True)  # Активен ли пункт меню
