from datetime import date, datetime, time, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, ComplaintCategory, User
from ..schemas import ReportOut
from .auth import require_role
from .complaints import complaints_to_dicts
from .dashboard import STATUSES

# Member 5 (Luqman): reports for the super admin.
# The super admin picks a date range and (if they want) one category,
# and gets every complaint sent in that time. The page can then print it or download it as a CSV file.
router = APIRouter(prefix="/reports", tags=["Reports"])


# example: /api/reports?start=2026-12-01&end=2026-12-31&category_id=2
# leave category_id out to get all categories
@router.get("", response_model=ReportOut)
def get_report(
    start: date,
    end: date,
    category_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN")),
):
    if start > end:
        raise HTTPException(status_code=400, detail="The start date must be before the end date.")

    # from the first second of the start day until the end of the end day
    from_time = datetime.combine(start, time.min)
    until_time = datetime.combine(end + timedelta(days=1), time.min)

    query = db.query(Complaint).filter(Complaint.created_at >= from_time, Complaint.created_at < until_time)

    category_name = None
    if category_id is not None:
        category = db.query(ComplaintCategory).filter(ComplaintCategory.id == category_id).first()
        if not category:
            raise HTTPException(status_code=404, detail="Category not found.")
        category_name = category.name
        query = query.filter(Complaint.category_id == category_id)

    # oldest first, so the report reads like a diary
    items = query.order_by(Complaint.created_at, Complaint.id).all()

    # how many of them are in each status
    by_status = {status: 0 for status in STATUSES}
    for item in items:
        if item.status in by_status:
            by_status[item.status] += 1

    return {
        "start": start,
        "end": end,
        "category_name": category_name,
        "total": len(items),
        "by_status": by_status,
        "complaints": complaints_to_dicts(items, db),
    }
