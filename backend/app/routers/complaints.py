import secrets
import string
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, ComplaintCategory, ComplaintResolveHistory, User
from ..schemas import CategoryOut, ComplaintCreate, ComplaintOut
from .auth import get_current_user, require_role
from .complaint_limits import check_open_limit
from .notifications import notify_role, notify_student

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


# turn complaints into the shape the pages need.
# All names are loaded with 3 queries in total, not 4 queries for every complaint,
# so a list of 10,000 complaints stays fast.
def complaints_to_dicts(items, db):
    if not items:
        return []
    user_ids = {i.user_id for i in items if i.user_id} | {i.assignee_id for i in items if i.assignee_id}
    names = dict(db.query(User.id, User.name).filter(User.id.in_(user_ids)).all()) if user_ids else {}
    categories = dict(db.query(ComplaintCategory.id, ComplaintCategory.name).all())
    notes = {}
    histories = (
        db.query(ComplaintResolveHistory.complaint_id, ComplaintResolveHistory.resolution_note)
        .filter(ComplaintResolveHistory.complaint_id.in_([i.id for i in items]))
        .order_by(ComplaintResolveHistory.id.asc())
        .all()
    )
    for complaint_id, note in histories:
        notes[complaint_id] = note   # the newest one wins
    return [
        {
            "id": item.id,
            "user_id": item.user_id,
            "category_id": item.category_id,
            "category_name": categories.get(item.category_id),
            "description": item.description,
            "status": item.status,
            "ref_id": item.ref_id,
            "assignee_id": item.assignee_id,
            "student_name": names.get(item.user_id),
            "assignee_name": names.get(item.assignee_id),
            "resolution_note": notes.get(item.id),
            "created_at": item.created_at,
            "updated_at": item.updated_at,
        }
        for item in items
    ]


def complaint_to_dict(item, db):
    return complaints_to_dicts([item], db)[0]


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
    return complaints_to_dicts(items, db)


# signed-in student submits a complaint (student comes from the token)
@router.post("/", response_model=ComplaintOut, status_code=201)
def create_complaint(payload: ComplaintCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "STUDENT":
        raise HTTPException(status_code=403, detail="Only students can submit complaints.")

    check_open_limit(db, current_user)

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
    # Member 5: tell everyone who handles this category (flush gives the new complaint its id)
    db.flush()
    role = CATEGORY_ROLE.get(category.name)
    if role:
        notify_role(db, role, item.id, f"New {category.name} complaint {item.ref_id} is waiting to be taken.")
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
    # Member 5: tell the student, only when this person really took it
    if changed == 1:
        notify_student(db, item, f"Your complaint {item.ref_id} was taken by {current_user.name} and is now In Review.")
    db.commit()
    if changed == 0:
        raise HTTPException(status_code=409, detail="This complaint is already taken.")

    db.refresh(item)
    return complaint_to_dict(item, db)
