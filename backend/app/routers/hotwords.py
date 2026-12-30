from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Hotword
from app.schemas import HotwordCreate, HotwordOut

router = APIRouter(prefix="/api/hotwords", tags=["hotwords"])


@router.get("", response_model=list[HotwordOut])
def list_hotwords(db: Session = Depends(get_db)) -> list[Hotword]:
    return db.query(Hotword).order_by(Hotword.id.asc()).all()


@router.post("", response_model=HotwordOut)
def create_hotword(payload: HotwordCreate, db: Session = Depends(get_db)) -> Hotword:
    hotword = Hotword(word=payload.word.strip(), weight=payload.weight)
    db.add(hotword)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="热词已存在") from exc
    db.refresh(hotword)
    return hotword


@router.delete("/{hotword_id}")
def delete_hotword(hotword_id: int, db: Session = Depends(get_db)) -> dict[str, bool]:
    hotword = db.get(Hotword, hotword_id)
    if hotword is None:
        raise HTTPException(status_code=404, detail="热词不存在")
    db.delete(hotword)
    db.commit()
    return {"ok": True}
