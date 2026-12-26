from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, ComplaintCategory, User
from ..schemas import DashboardOut
from .auth import require_role

router = APIRouter(prefix="/dashboard", tags=["Super Admin Dashboard"])

STATUSES = ["PENDING", "IN_REVIEW", "RESOLVED", "REJECTED"]
ADMIN_ROLES = ["ADMIN", "FOCAL", "GENERAL", "EXAM"]


# numbers for the super admin: complaints by category and status, and who holds each role
@router.get("", response_model=DashboardOut)
def get_dashboard(db: Session = Depends(get_db), current_user: User = Depends(require_role("ADMIN"))):
    # one row for each category and status, for example (1, "PENDING", 3)
    rows = (
        db.query(Complaint.category_id, Complaint.status, func.count(Complaint.id))
        .group_by(Complaint.category_id, Complaint.status)
        .all()
    )

    categories = db.query(ComplaintCategory).order_by(ComplaintCategory.id).all()
    by_category = []
    for category in categories:
        counts = {status: 0 for status in STATUSES}
        for category_id, status, number in rows:
            if category_id == category.id and status in counts:
                counts[status] = number
        by_category.append({"name": category.name, "counts": counts, "total": sum(counts.values())})

    # complaints whose category is missing (old data) get their own row, so the rows add up to the total
    known_ids = {category.id for category in categories}
    other = {status: 0 for status in STATUSES}
    for category_id, status, number in rows:
        if category_id not in known_ids and status in other:
            other[status] += number
    if sum(other.values()):
        by_category.append({"name": "No category", "counts": other, "total": sum(other.values())})

    by_status = {status: 0 for status in STATUSES}
    for category_id, status, number in rows:
        if status in by_status:
            by_status[status] += number

    role_holders = db.query(User).filter(User.role.in_(ADMIN_ROLES)).order_by(User.id).all()
    return {
        "total": sum(by_status.values()),
        "by_status": by_status,
        "by_category": by_category,
        "role_holders": role_holders,
    }
