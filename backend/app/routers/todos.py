from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Meeting, Todo
from app.schemas import TodoCreate, TodoOut, TodoUpdate

router = APIRouter(prefix="/api/todos", tags=["todos"])


def _get_todo(db: Session, todo_id: int) -> Todo:
    todo = db.get(Todo, todo_id)
    if todo is None:
        raise HTTPException(status_code=404, detail="待办不存在")
    return todo


@router.get("", response_model=list[TodoOut])
def list_todos(db: Session = Depends(get_db)) -> list[Todo]:
    return db.query(Todo).order_by(Todo.done.asc(), Todo.id.desc()).all()


@router.post("", response_model=TodoOut)
def create_todo(payload: TodoCreate, db: Session = Depends(get_db)) -> Todo:
    if payload.meeting_id is not None and db.get(Meeting, payload.meeting_id) is None:
        raise HTTPException(status_code=404, detail="会议不存在")
    todo = Todo(title=payload.title.strip(), meeting_id=payload.meeting_id, due_at=payload.due_at)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@router.patch("/{todo_id}", response_model=TodoOut)
def update_todo(todo_id: int, payload: TodoUpdate, db: Session = Depends(get_db)) -> Todo:
    todo = _get_todo(db, todo_id)
    if payload.title is not None:
        todo.title = payload.title.strip()
    if payload.done is not None:
        todo.done = payload.done
    if "due_at" in payload.model_fields_set:
        todo.due_at = payload.due_at
    todo.updated_at = datetime.now(UTC)
    db.commit()
    db.refresh(todo)
    return todo


@router.delete("/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)) -> dict[str, bool]:
    todo = _get_todo(db, todo_id)
    db.delete(todo)
    db.commit()
    return {"ok": True}
