from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, User
from ..schemas import ComplaintLimitOut
from .auth import get_current_user

router = APIRouter(prefix="/complaints-limit", tags=["Complaint Limits"])

MAX_COMPLAINTS_PER_DAY = 3


# count the complaints this student made since midnight today
def count_today(db, user_id):
    start_of_today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    return db.query(Complaint).filter(Complaint.user_id == user_id, Complaint.created_at >= start_of_today).count()


# stop the student if the daily limit is used up
def check_daily_limit(db, user):
    if count_today(db, user.id) >= MAX_COMPLAINTS_PER_DAY:
        raise HTTPException(status_code=429, detail="Daily complaint limit reached.")


# signed-in student sees how many complaints are left today
@router.get("/me", response_model=ComplaintLimitOut)
def my_limit(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "STUDENT":
        raise HTTPException(status_code=403, detail="Only students have a complaint limit.")

    used = count_today(db, current_user.id)
    remaining = max(MAX_COMPLAINTS_PER_DAY - used, 0)
    return {"limit": MAX_COMPLAINTS_PER_DAY, "used": used, "remaining": remaining}
