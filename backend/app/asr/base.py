from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Protocol


@dataclass
class AsrResult:
    text: str
    is_final: bool
    mode: str
    start_ms: int | None = None
    end_ms: int | None = None
    speaker_id: str | None = None
    speaker_name: str | None = None
    raw: dict | None = None


class AsrSession(Protocol):
    async def start(self, wav_name: str, hotwords: dict[str, int] | None = None) -> None: ...

    async def send_audio(self, chunk: bytes) -> None: ...

    async def finish(self) -> None: ...

    def results(self) -> AsyncIterator[AsrResult]: ...

    async def close(self) -> None: ...
