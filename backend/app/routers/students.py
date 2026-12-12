from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from ..models import User
from ..schemas import UserOut

router = APIRouter(prefix="/students", tags=["Students"])


@router.get("", response_model=list[UserOut])
def list_users(role: str | None = None, db: Session = Depends(get_db)):
    query = db.query(User)
    if role:
        query = query.filter(User.role == role.upper())
    return (
        db.query(User)
        .filter(func.upper(User.role) == "STUDENT")
        .order_by(User.id)
        .all()
    )
