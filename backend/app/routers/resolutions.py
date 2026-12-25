from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, ComplaintResolveHistory, User
from ..schemas import ComplaintOut, ResolveComplaint
from .auth import require_role
from .complaints import complaint_to_dict, get_my_complaint
from .notifications import notify_student

router = APIRouter(prefix="/complaints", tags=["Complaint Resolution"])


# close a complaint and save who decided (used by resolve and reject)
def close_complaint(db, complaint_id, user, status, note):
    item = get_my_complaint(db, complaint_id, user)
    if item.status in ["RESOLVED", "REJECTED"]:
        raise HTTPException(status_code=400, detail="This complaint is already closed.")
    if item.status == "PENDING":
        raise HTTPException(status_code=400, detail="Take this complaint first.")
    if item.assignee_id != user.id:
        raise HTTPException(status_code=403, detail="Only the person who took this complaint can close it.")

    # works only while it is still IN_REVIEW, so a double click cannot close it twice
    changed = (
        db.query(Complaint)
        .filter(Complaint.id == complaint_id, Complaint.status == "IN_REVIEW")
        .update({"status": status}, synchronize_session=False)
    )
    if changed == 0:
        db.rollback()
        raise HTTPException(status_code=400, detail="This complaint is already closed.")

    history = ComplaintResolveHistory(
        student_id=item.user_id,
        complaint_id=item.id,
        resolver_id=user.id,
        resolution_status=status,
        resolution_note=note,
    )
    db.add(history)
    # Member 5: tell the student
    if status == "RESOLVED":
        notify_student(db, item, f"Your complaint {item.ref_id} was resolved. Open your complaints to read the note.")
    else:
        notify_student(db, item, f"Your complaint {item.ref_id} was rejected.")
    db.commit()
    db.refresh(item)
    return complaint_to_dict(item, db)


# the person who took the complaint resolves it with a note
@router.post("/{complaint_id}/resolve", response_model=ComplaintOut)
def resolve_complaint(
    complaint_id: int,
    payload: ResolveComplaint,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN", "FOCAL", "GENERAL", "EXAM")),
):
    note = payload.resolution_note.strip()
    if len(note) < 3:
        raise HTTPException(status_code=400, detail="Write a resolution note first.")
    return close_complaint(db, complaint_id, current_user, "RESOLVED", note)


# the person who took the complaint rejects it (no reason needed)
@router.post("/{complaint_id}/reject", response_model=ComplaintOut)
def reject_complaint(
    complaint_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN", "FOCAL", "GENERAL", "EXAM")),
):
    return close_complaint(db, complaint_id, current_user, "REJECTED", "")
