import asyncio
from collections.abc import AsyncIterator

from app.asr.base import AsrResult


class MockAsrSession:
    """本地联调用的占位识别器，不依赖 FunASR 模型。"""

    def __init__(self) -> None:
        self._queue: asyncio.Queue[AsrResult | None] = asyncio.Queue()
        self._bytes = 0
        self._started = False

    async def start(self, wav_name: str, hotwords: dict[str, int] | None = None) -> None:
        self._started = True
        hint = "、".join((hotwords or {}).keys())
        text = "模拟转写已开始" + (f"，热词：{hint}" if hint else "")
        await self._queue.put(AsrResult(text=text, is_final=False, mode="mock-online"))

    async def send_audio(self, chunk: bytes) -> None:
        if not self._started:
            raise RuntimeError("模拟识别会话尚未开始")
        self._bytes += len(chunk)
        if self._bytes >= 16000 * 2:
            seconds = self._bytes / (16000 * 2)
            await self._queue.put(
                AsrResult(
                    text=f"已接收约 {seconds:.1f} 秒音频",
                    is_final=False,
                    mode="mock-online",
                )
            )
            self._bytes = 0

    async def finish(self) -> None:
        await self._queue.put(
            AsrResult(text="模拟转写结束。当前未连接 FunASR，结果仅用于联调。", is_final=True, mode="mock-offline")
        )
        await self._queue.put(None)

    async def results(self) -> AsyncIterator[AsrResult]:
        while True:
            item = await self._queue.get()
            if item is None:
                break
            yield item

    async def close(self) -> None:
        await self._queue.put(None)
