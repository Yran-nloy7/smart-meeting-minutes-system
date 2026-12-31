import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.asr.factory import create_asr_session
from app.audio_store import append_pcm, finalize_wav
from app.config import settings
from app.db import SessionLocal
from app.models import Hotword, Meeting, TranscriptSegment
from app.speaker.factory import create_speaker_engine

router = APIRouter()


def _hotword_map(db: Session) -> dict[str, int]:
    return {item.word: item.weight for item in db.query(Hotword).all()}


@router.websocket("/ws/meetings/{meeting_id}")
async def meeting_socket(websocket: WebSocket, meeting_id: int) -> None:
    await websocket.accept()
    db = SessionLocal()
    asr = create_asr_session()
    speaker = create_speaker_engine()
    reader_task: asyncio.Task | None = None

    try:
        meeting = db.get(Meeting, meeting_id)
        if meeting is None:
            await websocket.send_json({"type": "error", "message": "会议不存在"})
            await websocket.close()
            return

        meeting.status = "recording"
        db.commit()

        try:
            await asr.start(wav_name=f"meeting_{meeting_id}", hotwords=_hotword_map(db))
        except Exception as exc:
            await websocket.send_json(
                {
                    "type": "error",
                    "message": f"无法连接识别引擎 {settings.asr_engine}: {exc}",
                }
            )
            await websocket.close()
            return

        await websocket.send_json(
            {
                "type": "ready",
                "meeting_id": meeting_id,
                "asr_engine": settings.asr_engine,
                "speaker_engine": speaker.name,
            }
        )

        async def pump_results() -> None:
            async for result in asr.results():
                annotated = await speaker.annotate(result)
                payload = {
                    "type": "final" if annotated.is_final else "partial",
                    "text": annotated.text,
                    "mode": annotated.mode,
                    "start_ms": annotated.start_ms,
                    "end_ms": annotated.end_ms,
                    "speaker_id": annotated.speaker_id,
                    "speaker_name": annotated.speaker_name,
                }
                if annotated.is_final:
                    segment = TranscriptSegment(
                        meeting_id=meeting_id,
                        text=annotated.text,
                        start_ms=annotated.start_ms,
                        end_ms=annotated.end_ms,
                        speaker_id=annotated.speaker_id,
                        speaker_name=annotated.speaker_name,
                        source=settings.asr_engine,
                    )
                    db.add(segment)
                    db.commit()
                    db.refresh(segment)
                    payload["id"] = segment.id
                await websocket.send_json(payload)

        reader_task = asyncio.create_task(pump_results())

        while True:
            message = await websocket.receive()
            if message.get("type") == "websocket.disconnect":
                break
            if "bytes" in message and message["bytes"] is not None:
                append_pcm(meeting_id, message["bytes"])
                await asr.send_audio(message["bytes"])
                continue
            if "text" in message and message["text"]:
                data = json.loads(message["text"])
                if data.get("type") == "stop":
                    await asr.finish()
                    break
    except WebSocketDisconnect:
        try:
            await asr.finish()
        except Exception:
            pass
    finally:
        if reader_task:
            try:
                await asyncio.wait_for(reader_task, timeout=30)
            except Exception:
                reader_task.cancel()
        await asr.close()
        meeting = db.get(Meeting, meeting_id)
        if meeting is not None:
            wav = finalize_wav(meeting_id)
            if wav:
                meeting.audio_path = wav
            if meeting.status == "recording":
                meeting.status = "stopped"
            db.commit()
        db.close()
        try:
            await websocket.send_json({"type": "ended", "meeting_id": meeting_id})
        except Exception:
            pass
