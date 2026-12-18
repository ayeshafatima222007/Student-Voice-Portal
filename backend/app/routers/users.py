from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import UserOut
from .auth import require_role

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("", response_model=list[UserOut], dependencies=[Depends(require_role("ADMIN"))])
def list_users(role: str | None = None, db: Session = Depends(get_db)):
    query = db.query(User)
    if role:
        query = query.filter(User.role == role.upper())
    return query.order_by(User.id).all()
