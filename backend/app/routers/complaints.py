import secrets
import string
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, ComplaintCategory, User
from ..schemas import (
    CategoryOut,
    ComplaintAssign,
    ComplaintCreate,
    ComplaintOut,
    ComplaintStatusUpdate,
)
from .auth import get_current_user
from .complaint_limits import check_daily_limit

router = APIRouter(prefix="/complaints", tags=["Complaints"])
ALLOWED_DIRECT_STATUSES = {"PENDING", "APPROVED", "IN_REVIEW", "REJECTED"}
 

def make_ref_id():
    chars = string.ascii_uppercase + string.digits
    return "SVP-" + "".join(secrets.choice(chars) for _ in range(8))


def complaint_to_dict(item, db):
    student = (
        db.query(User).filter(User.id == item.user_id).first()
        if (item.user_id and not item.is_anonymous)
        else None
    )
    category = (
        db.query(ComplaintCategory).filter(ComplaintCategory.id == item.category_id).first()
        if item.category_id
        else None
    )
    assignee = (
        db.query(User).filter(User.id == item.assignee_id).first()
        if item.assignee_id
        else None
    )
    return {
        "id": item.id,
        "user_id": None if item.is_anonymous else item.user_id,
        "category_id": item.category_id,
        "category_name": category.name if category else None,
        "is_anonymous": item.is_anonymous,
        "description": item.description,
        "status": item.status,
        "ref_id": item.ref_id,
        "assigned_role": item.assigned_role,
        "assignee_id": item.assignee_id,
        "student_name": "Anonymous" if item.is_anonymous else (student.name if student else None),
        "assignee_name": assignee.name if assignee else None,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(ComplaintCategory).order_by(ComplaintCategory.id.asc()).all()


@router.get("/", response_model=list[ComplaintOut])
def list_complaints(
    user_id: int | None = None,
    category_id: int | None = None,
    assignee_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Complaint)
    if user_id is not None:
        query = query.filter(Complaint.user_id == user_id, Complaint.is_anonymous.is_(False))
    if category_id is not None:
        query = query.filter(Complaint.category_id == category_id)
    if assignee_id is not None:
        query = query.filter(Complaint.assignee_id == assignee_id)
    items = query.order_by(Complaint.id.desc()).all()
    return [complaint_to_dict(item, db) for item in items]


# signed-in student submits a complaint (student comes from the token)
@router.post("/", response_model=ComplaintOut, status_code=201)
def create_complaint(payload: ComplaintCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "STUDENT":
        raise HTTPException(status_code=403, detail="Only students can submit complaints.")

    check_daily_limit(db, current_user)

    user_id = None
    if not payload.is_anonymous:
        user_id = current_user.id

    if payload.category_id is not None:
        category = db.query(ComplaintCategory).filter(ComplaintCategory.id == payload.category_id).first()
        if not category:
            raise HTTPException(status_code=400, detail="Selected complaint category does not exist.")

    item = Complaint(
        user_id=user_id,
        category_id=payload.category_id,
        is_anonymous=payload.is_anonymous,
        description=payload.description,
        status="PENDING",
        ref_id=payload.ref_id or make_ref_id(),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return complaint_to_dict(item, db)


@router.patch("/{complaint_id}/assign", response_model=ComplaintOut)
def assign_complaint(complaint_id: int, payload: ComplaintAssign, db: Session = Depends(get_db)):
    item = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Complaint not found.")

    staff = db.query(User).filter(User.id == payload.assignee_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Assignee not found.")
    if staff.role.upper() != payload.assigned_role.upper():
        raise HTTPException(status_code=400, detail="Selected staff member does not match the selected role.")

    item.assigned_role = payload.assigned_role.upper()
    item.assignee_id = payload.assignee_id
    if item.status == "PENDING":
        item.status = "IN_REVIEW"
    db.commit()
    db.refresh(item)
    return complaint_to_dict(item, db)


@router.patch("/{complaint_id}/status", response_model=ComplaintOut)
def update_status(complaint_id: int, payload: ComplaintStatusUpdate, db: Session = Depends(get_db)):
    status = payload.status.upper()
    if status not in ALLOWED_DIRECT_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status.")
    item = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Complaint not found.")
    if item.status in {"RESOLVED", "REJECTED"}:
        raise HTTPException(status_code=400, detail="This complaint is already closed.")
    item.status = status
    db.commit()
    db.refresh(item)
    return complaint_to_dict(item, db)
