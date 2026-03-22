from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from sqlalchemy import select, func, or_, asc, desc

from app.db import get_db
from app.models import Todo, User
from app.schemas import TodoCreate, TodoUpdate, TodoOut, TodoListResponse
from app.deps import get_current_user

router = APIRouter(prefix='/todos', tags=['todos'])

@router.post('', response_model=TodoOut)
def create_todo(
        payload: TodoCreate,
        db: Session = Depends(get_db),
        user: User = Depends(get_current_user)
):
    todo = Todo(
        title=payload.title,
        description=payload.description,
        owner_id=user.id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo

@router.get("", response_model=TodoListResponse)
def list_todos(
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=100),
        q: str | None = Query(default=None),
        sort: str = Query(default='id'),
        order: str = Query(default='asc'),
        db: Session = Depends(get_db),
        user: User = Depends(get_current_user)
):
    base = select(Todo).where(Todo.owner_id == user.id)

    if q:
        like = f'%{q}%'
        base = base.where(or_(Todo.title.ilike(like), Todo.description.ilike(like)))

    total_stmt = select(func.count()).select_from(base.subquery())
    total = db.execute(total_stmt).scalar_one()

    sort_col = {
        "id": Todo.id,
        'title': Todo.title,
        "created_at": Todo.created_at
    }.get(sort, Todo.id)

    order_fn = desc if order.lower() == 'desc' else asc
    base = base.order_by(order_fn(sort_col))

    items = db.execute(
        base.offset((page - 1) * limit).limit(limit)
    ).scalars().all()

    return { 'data': items, 'page': page, 'limit':limit, 'total':total}
