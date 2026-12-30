from app.asr.funasr_client import FunasrSession
from app.asr.mock_engine import MockAsrSession
from app.config import settings


def create_asr_session():
    if settings.asr_engine == "mock":
        return MockAsrSession()
    return FunasrSession()
