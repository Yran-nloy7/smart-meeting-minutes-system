from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models  # noqa: F401
from app.config import settings
from app.db import Base, engine, ensure_schema
from app.realtime import router as realtime_router
from app.routers.health import router as health_router
from app.routers.hotwords import router as hotword_router
from app.routers.meetings import router as meeting_router
from app.routers.todos import router as todo_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_schema()
    yield


Base.metadata.create_all(bind=engine)
ensure_schema()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health_router)
app.include_router(meeting_router)
app.include_router(todo_router)
app.include_router(hotword_router)
app.include_router(realtime_router)
