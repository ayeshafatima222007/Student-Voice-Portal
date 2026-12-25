from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, User
from ..schemas import ComplaintLimitOut
from .auth import get_current_user

router = APIRouter(prefix="/complaints-limit", tags=["Complaint Limits"])

MAX_OPEN_COMPLAINTS = 2

# a complaint is open until it is resolved or rejected
OPEN_STATUSES = ["PENDING", "IN_REVIEW"]


# count this student's open complaints (Pending or In Review)
def count_open(db, user_id):
    return db.query(Complaint).filter(Complaint.user_id == user_id, Complaint.status.in_(OPEN_STATUSES)).count()


# stop the student if they already have 2 open complaints
def check_open_limit(db, user):
    user_id = user.id
    # start fresh, then lock this student's row until the new complaint is saved,
    # so complaints sent at the same moment are counted one by one
    db.commit()
    db.query(User).filter(User.id == user_id).with_for_update().first()
    if count_open(db, user_id) >= MAX_OPEN_COMPLAINTS:
        raise HTTPException(status_code=429, detail="You already have 2 open complaints. Wait until one is resolved or rejected.")


# signed-in student sees how many more complaints they can submit now
@router.get("/me", response_model=ComplaintLimitOut)
def my_limit(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "STUDENT":
        raise HTTPException(status_code=403, detail="Only students have a complaint limit.")

    used = count_open(db, current_user.id)
    remaining = max(MAX_OPEN_COMPLAINTS - used, 0)
    return {"limit": MAX_OPEN_COMPLAINTS, "used": used, "remaining": remaining}