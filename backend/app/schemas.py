from datetime import datetime

from pydantic import BaseModel, Field


class MeetingCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class MeetingUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    pinned: bool | None = None
    sort_order: int | None = None


class MeetingOut(BaseModel):
    id: int
    title: str
    status: str
    created_at: datetime
    started_at: datetime | None
    ended_at: datetime | None
    pinned: bool = False
    sort_order: int = 0
    has_audio: bool = False

    model_config = {"from_attributes": True}


class TranscriptOut(BaseModel):
    id: int
    meeting_id: int
    text: str
    start_ms: int | None
    end_ms: int | None
    speaker_id: str | None
    speaker_name: str | None
    source: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TranscriptUpdate(BaseModel):
    text: str | None = Field(default=None, min_length=1)
    speaker_name: str | None = Field(default=None, max_length=64)


class HotwordCreate(BaseModel):
    word: str = Field(min_length=1, max_length=64)
    weight: int = Field(default=20, ge=1, le=100)


class HotwordOut(BaseModel):
    id: int
    word: str
    weight: int
    created_at: datetime

    model_config = {"from_attributes": True}


class HealthOut(BaseModel):
    status: str
    asr_engine: str
    speaker_engine: str
    funasr_reachable: bool


class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    meeting_id: int | None = None
    due_at: datetime | None = None


class TodoUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    done: bool | None = None
    due_at: datetime | None = None


class TodoOut(BaseModel):
    id: int
    title: str
    done: bool
    meeting_id: int | None
    due_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
