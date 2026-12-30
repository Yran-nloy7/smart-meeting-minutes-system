from typing import Protocol

from app.asr.base import AsrResult


class SpeakerEngine(Protocol):
    name: str

    async def annotate(self, result: AsrResult) -> AsrResult: ...
