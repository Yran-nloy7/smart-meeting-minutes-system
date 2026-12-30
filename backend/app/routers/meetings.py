from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Meeting, TranscriptSegment
from app.schemas import MeetingCreate, MeetingOut, TranscriptOut

router = APIRouter(prefix="/api/meetings", tags=["meetings"])


def _get_meeting(db: Session, meeting_id: int) -> Meeting:
    meeting = db.get(Meeting, meeting_id)
    if meeting is None:
        raise HTTPException(status_code=404, detail="会议不存在")
    return meeting


@router.post("", response_model=MeetingOut)
def create_meeting(payload: MeetingCreate, db: Session = Depends(get_db)) -> Meeting:
    meeting = Meeting(title=payload.title.strip(), status="created")
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    return meeting


@router.get("", response_model=list[MeetingOut])
def list_meetings(db: Session = Depends(get_db)) -> list[Meeting]:
    return db.query(Meeting).order_by(Meeting.id.desc()).all()


@router.get("/{meeting_id}", response_model=MeetingOut)
def get_meeting(meeting_id: int, db: Session = Depends(get_db)) -> Meeting:
    return _get_meeting(db, meeting_id)


@router.post("/{meeting_id}/start", response_model=MeetingOut)
def start_meeting(meeting_id: int, db: Session = Depends(get_db)) -> Meeting:
    meeting = _get_meeting(db, meeting_id)
    if meeting.status == "recording":
        return meeting
    meeting.status = "recording"
    meeting.started_at = datetime.now(UTC)
    meeting.ended_at = None
    db.commit()
    db.refresh(meeting)
    return meeting


@router.post("/{meeting_id}/stop", response_model=MeetingOut)
def stop_meeting(meeting_id: int, db: Session = Depends(get_db)) -> Meeting:
    meeting = _get_meeting(db, meeting_id)
    meeting.status = "stopped"
    meeting.ended_at = datetime.now(UTC)
    db.commit()
    db.refresh(meeting)
    return meeting


@router.get("/{meeting_id}/transcripts", response_model=list[TranscriptOut])
def list_transcripts(meeting_id: int, db: Session = Depends(get_db)) -> list[TranscriptSegment]:
    _get_meeting(db, meeting_id)
    return (
        db.query(TranscriptSegment)
        .filter(TranscriptSegment.meeting_id == meeting_id)
        .order_by(TranscriptSegment.id.asc())
        .all()
    )
