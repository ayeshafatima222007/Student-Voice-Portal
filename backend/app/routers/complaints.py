import secrets
import string
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, ComplaintCategory, ComplaintResolveHistory, User
from ..schemas import CategoryOut, ComplaintCreate, ComplaintOut
from .auth import get_current_user, require_role
from .complaint_limits import check_open_limit

router = APIRouter(prefix="/complaints", tags=["Complaints"])

# which role handles which category
CATEGORY_ROLE = {
    "Discipline": "ADMIN",
    "Scholarship": "FOCAL",
    "General": "GENERAL",
    "Exam": "EXAM",
}


# the ids of the categories that this person handles
def get_my_category_ids(db, user):
    names = [name for name, role in CATEGORY_ROLE.items() if role == user.role]
    categories = db.query(ComplaintCategory).filter(ComplaintCategory.name.in_(names)).all()
    return [category.id for category in categories]


# find one complaint and check that it belongs to this person's category
def get_my_complaint(db, complaint_id, user):
    item = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Complaint not found.")
    if item.category_id not in get_my_category_ids(db, user):
        raise HTTPException(status_code=403, detail="You are not allowed to do this.")
    return item


def make_ref_id():
    chars = string.ascii_uppercase + string.digits
    return "SVP-" + "".join(secrets.choice(chars) for _ in range(8))


def complaint_to_dict(item, db):
    student = (
        db.query(User).filter(User.id == item.user_id).first()
        if item.user_id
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
    history = (
        db.query(ComplaintResolveHistory)
        .filter(ComplaintResolveHistory.complaint_id == item.id)
        .order_by(ComplaintResolveHistory.id.desc())
        .first()
    )
    return {
        "id": item.id,
        "user_id": item.user_id,
        "category_id": item.category_id,
        "category_name": category.name if category else None,
        "description": item.description,
        "status": item.status,
        "ref_id": item.ref_id,
        "assignee_id": item.assignee_id,
        "student_name": student.name if student else None,
        "assignee_name": assignee.name if assignee else None,
        "resolution_note": history.resolution_note if history else None,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }


# any signed-in person can read the categories (the complaint form needs them)
@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(ComplaintCategory).order_by(ComplaintCategory.id.asc()).all()


# a sub admin or the super admin sees the complaints of their own category
@router.get("/", response_model=list[ComplaintOut])
def list_complaints(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN", "FOCAL", "GENERAL", "EXAM")),
):
    my_category_ids = get_my_category_ids(db, current_user)
    items = (
        db.query(Complaint)
        .filter(Complaint.category_id.in_(my_category_ids))
        .order_by(Complaint.id.desc())
        .all()
    )
    return [complaint_to_dict(item, db) for item in items]


# signed-in student submits a complaint (student comes from the token)
@router.post("/", response_model=ComplaintOut, status_code=201)
def create_complaint(payload: ComplaintCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "STUDENT":
        raise HTTPException(status_code=403, detail="Only students can submit complaints.")

    check_open_limit(db, current_user)

    if payload.category_id is not None:
        category = db.query(ComplaintCategory).filter(ComplaintCategory.id == payload.category_id).first()
        if not category:
            raise HTTPException(status_code=400, detail="Selected complaint category does not exist.")

    item = Complaint(
        user_id=current_user.id,
        category_id=payload.category_id,
        description=payload.description,
        status="PENDING",
        ref_id=make_ref_id(),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return complaint_to_dict(item, db)


# take a pending complaint (only the first person succeeds)
@router.post("/{complaint_id}/take", response_model=ComplaintOut)
def take_complaint(
    complaint_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN", "FOCAL", "GENERAL", "EXAM")),
):
    item = get_my_complaint(db, complaint_id, current_user)

    # one update that works only while the complaint is still PENDING
    changed = (
        db.query(Complaint)
        .filter(Complaint.id == complaint_id, Complaint.status == "PENDING")
        .update({"status": "IN_REVIEW", "assignee_id": current_user.id}, synchronize_session=False)
    )
    db.commit()
    if changed == 0:
        raise HTTPException(status_code=409, detail="This complaint is already taken.")

    db.refresh(item)
    return complaint_to_dict(item, db)
