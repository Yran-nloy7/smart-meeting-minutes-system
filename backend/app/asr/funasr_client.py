import asyncio
import json
from collections.abc import AsyncIterator

import websockets
from websockets.exceptions import ConnectionClosed

from app.asr.base import AsrResult
from app.config import settings


def _speaker_name(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    name = value.strip()
    if not name or name.lower() == "unknown":
        return None
    return name


class FunasrSession:
    def __init__(self, url: str | None = None) -> None:
        self.url = url or settings.funasr_ws_url
        self._ws = None
        self._queue: asyncio.Queue[AsrResult | None] = asyncio.Queue()
        self._reader_task: asyncio.Task | None = None

    async def start(self, wav_name: str, hotwords: dict[str, int] | None = None) -> None:
        self._ws = await websockets.connect(
            self.url,
            subprotocols=["binary"],
            open_timeout=5,
            ping_interval=None,
        )
        payload = {
            "mode": "2pass",
            "chunk_size": [8, 8, 4],
            "chunk_interval": 10,
            "wav_name": wav_name,
            "is_speaking": True,
            "wav_format": "pcm",
            "audio_fs": 16000,
            "itn": True,
        }
        if hotwords:
            payload["hotwords"] = json.dumps(hotwords, ensure_ascii=False)
        await self._ws.send(json.dumps(payload, ensure_ascii=False))
        self._reader_task = asyncio.create_task(self._read_loop())

    async def send_audio(self, chunk: bytes) -> None:
        if self._ws is None:
            raise RuntimeError("FunASR 会话尚未开始")
        await self._ws.send(chunk)

    async def finish(self) -> None:
        if self._ws is None:
            return
        await self._ws.send(json.dumps({"is_speaking": False, "is_end": True}))

    async def results(self) -> AsyncIterator[AsrResult]:
        while True:
            item = await self._queue.get()
            if item is None:
                break
            yield item

    async def close(self) -> None:
        if self._reader_task:
            self._reader_task.cancel()
        if self._ws is not None:
            await self._ws.close()
            self._ws = None
        await self._queue.put(None)

    async def _read_loop(self) -> None:
        assert self._ws is not None
        try:
            async for message in self._ws:
                if not isinstance(message, str):
                    continue
                data = json.loads(message)
                if data.get("is_end"):
                    break
                text = (data.get("text") or "").strip()
                if not text:
                    continue
                mode = data.get("mode") or ""
                is_final = mode in {"2pass-offline", "offline"} or bool(data.get("is_final") and mode != "2pass-online")
                timestamp = data.get("timestamp")
                start_ms = end_ms = None
                if isinstance(timestamp, list) and timestamp:
                    first = timestamp[0]
                    last = timestamp[-1]
                    if isinstance(first, list) and first:
                        start_ms = int(first[0])
                    if isinstance(last, list) and len(last) > 1:
                        end_ms = int(last[1])
                await self._queue.put(
                    AsrResult(
                        text=text,
                        is_final=is_final,
                        mode=mode,
                        start_ms=start_ms,
                        end_ms=end_ms,
                        speaker_id=str(data["spk"]) if data.get("spk") is not None else None,
                        speaker_name=_speaker_name(data.get("spk_name")),
                        raw=data,
                    )
                )
        except ConnectionClosed:
            pass
        finally:
            await self._queue.put(None)


async def funasr_reachable(url: str | None = None) -> bool:
    target = url or settings.funasr_ws_url
    try:
        async with websockets.connect(target, subprotocols=["binary"], open_timeout=2, ping_interval=None):
            return True
    except Exception:
        return False
