from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.models.user import Base, engine, get_db
from app.routers import auth, system, docker, logs, menu

app = FastAPI(
    title="Server Monitoring API",
    description="API для мониторинга домашнего сервера с авторизацией",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    """Создание таблиц в базе данных при запуске"""
    Base.metadata.create_all(bind=engine)


# CORS middleware (разрешаем все источники для локальной разработки)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутеры
app.include_router(auth.router)
app.include_router(system.router)
app.include_router(docker.router)
app.include_router(logs.router)
app.include_router(menu.router)


@app.get("/")
def read_root():
    """Корневой endpoint"""
    return {
        "message": "Server Monitoring API",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
def health_check():
    """Проверка здоровья сервиса"""
    return {"status": "healthy"}
