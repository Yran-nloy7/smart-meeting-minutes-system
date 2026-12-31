from datetime import UTC, datetime
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Meeting, Todo, TranscriptSegment
from app.schemas import MeetingCreate, MeetingOut, MeetingUpdate, TranscriptOut, TranscriptUpdate

router = APIRouter(prefix="/api/meetings", tags=["meetings"])


def _get_meeting(db: Session, meeting_id: int) -> Meeting:
    meeting = db.get(Meeting, meeting_id)
    if meeting is None:
        raise HTTPException(status_code=404, detail="会议不存在")
    return meeting


def _out(meeting: Meeting) -> MeetingOut:
    payload = MeetingOut.model_validate(meeting)
    payload.has_audio = bool(meeting.audio_path and Path(meeting.audio_path).exists())
    return payload


@router.post("", response_model=MeetingOut)
def create_meeting(payload: MeetingCreate, db: Session = Depends(get_db)) -> MeetingOut:
    meeting = Meeting(title=payload.title.strip(), status="created")
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    return _out(meeting)


@router.get("", response_model=list[MeetingOut])
def list_meetings(db: Session = Depends(get_db)) -> list[MeetingOut]:
    rows = db.query(Meeting).order_by(Meeting.pinned.desc(), Meeting.sort_order.asc(), Meeting.id.desc()).all()
    return [_out(item) for item in rows]


@router.get("/{meeting_id}", response_model=MeetingOut)
def get_meeting(meeting_id: int, db: Session = Depends(get_db)) -> MeetingOut:
    return _out(_get_meeting(db, meeting_id))


@router.patch("/{meeting_id}", response_model=MeetingOut)
def update_meeting(meeting_id: int, payload: MeetingUpdate, db: Session = Depends(get_db)) -> MeetingOut:
    meeting = _get_meeting(db, meeting_id)
    if payload.title is not None:
        meeting.title = payload.title.strip()
    if payload.pinned is not None:
        meeting.pinned = payload.pinned
    if payload.sort_order is not None:
        meeting.sort_order = payload.sort_order
    db.commit()
    db.refresh(meeting)
    return _out(meeting)


@router.delete("/{meeting_id}")
def delete_meeting(meeting_id: int, db: Session = Depends(get_db)) -> dict[str, bool]:
    meeting = _get_meeting(db, meeting_id)
    db.query(Todo).filter(Todo.meeting_id == meeting_id).update({Todo.meeting_id: None})
    db.delete(meeting)
    db.commit()
    return {"ok": True}


@router.post("/{meeting_id}/start", response_model=MeetingOut)
def start_meeting(meeting_id: int, db: Session = Depends(get_db)) -> MeetingOut:
    meeting = _get_meeting(db, meeting_id)
    if meeting.status == "recording":
        return _out(meeting)
    meeting.status = "recording"
    meeting.started_at = datetime.now(UTC)
    meeting.ended_at = None
    db.commit()
    db.refresh(meeting)
    return _out(meeting)


@router.post("/{meeting_id}/stop", response_model=MeetingOut)
def stop_meeting(meeting_id: int, db: Session = Depends(get_db)) -> MeetingOut:
    meeting = _get_meeting(db, meeting_id)
    meeting.status = "stopped"
    meeting.ended_at = datetime.now(UTC)
    db.commit()
    db.refresh(meeting)
    return _out(meeting)


@router.get("/{meeting_id}/transcripts", response_model=list[TranscriptOut])
def list_transcripts(meeting_id: int, db: Session = Depends(get_db)) -> list[TranscriptSegment]:
    _get_meeting(db, meeting_id)
    return (
        db.query(TranscriptSegment)
        .filter(TranscriptSegment.meeting_id == meeting_id)
        .order_by(TranscriptSegment.id.asc())
        .all()
    )


@router.patch("/{meeting_id}/transcripts/{segment_id}", response_model=TranscriptOut)
def update_transcript(
    meeting_id: int,
    segment_id: int,
    payload: TranscriptUpdate,
    db: Session = Depends(get_db),
) -> TranscriptSegment:
    _get_meeting(db, meeting_id)
    segment = db.get(TranscriptSegment, segment_id)
    if segment is None or segment.meeting_id != meeting_id:
        raise HTTPException(status_code=404, detail="句子不存在")
    if payload.text is not None:
        segment.text = payload.text.strip()
    if payload.speaker_name is not None:
        name = payload.speaker_name.strip()
        segment.speaker_name = name or None
    db.commit()
    db.refresh(segment)
    return segment


@router.get("/{meeting_id}/audio")
def get_audio(meeting_id: int, db: Session = Depends(get_db)) -> FileResponse:
    meeting = _get_meeting(db, meeting_id)
    if not meeting.audio_path or not Path(meeting.audio_path).exists():
        raise HTTPException(status_code=404, detail="这场会还没有录音")
    return FileResponse(meeting.audio_path, media_type="audio/wav", filename=f"meeting_{meeting_id}.wav")
