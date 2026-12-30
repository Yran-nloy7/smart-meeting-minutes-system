from fastapi import APIRouter

from app.asr.funasr_client import funasr_reachable
from app.config import settings
from app.schemas import HealthOut

router = APIRouter(tags=["health"])


@router.get("/api/health", response_model=HealthOut)
async def health() -> HealthOut:
    reachable = False
    if settings.asr_engine == "funasr":
        reachable = await funasr_reachable()
    return HealthOut(
        status="ok",
        asr_engine=settings.asr_engine,
        speaker_engine=settings.speaker_engine,
        funasr_reachable=reachable,
    )
