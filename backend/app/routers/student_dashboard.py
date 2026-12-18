from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, User
from ..schemas import ComplaintOut, StudentSummaryOut
from .auth import get_current_user
from .complaint_limits import MAX_COMPLAINTS_PER_DAY, count_today
from .complaints import complaint_to_dict

router = APIRouter(prefix="/my", tags=["Student Dashboard"])


# signed-in student sees their own complaints, newest first
@router.get("/complaints", response_model=list[ComplaintOut])
def my_complaints(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "STUDENT":
        raise HTTPException(status_code=403, detail="Only students have a dashboard.")

    items = db.query(Complaint).filter(Complaint.user_id == current_user.id).order_by(Complaint.id.desc()).all()
    return [complaint_to_dict(item, db) for item in items]


# signed-in student sees their complaint counts and today's limit
@router.get("/summary", response_model=StudentSummaryOut)
def my_summary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "STUDENT":
        raise HTTPException(status_code=403, detail="Only students have a dashboard.")

    items = db.query(Complaint).filter(Complaint.user_id == current_user.id).all()
    by_status = {}
    for item in items:
        by_status[item.status] = by_status.get(item.status, 0) + 1

    used = count_today(db, current_user.id)
    remaining = max(MAX_COMPLAINTS_PER_DAY - used, 0)
    return {
        "total": len(items),
        "by_status": by_status,
        "limit": MAX_COMPLAINTS_PER_DAY,
        "used": used,
        "remaining": remaining,
    }
