from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, ComplaintResolveHistory, Meeting, User
from ..schemas import ResolveComplaint, ResolveHistoryOut

router = APIRouter(prefix="/resolutions", tags=["Complaint Resolution"])
ALLOWED_RESOLUTIONS = {"RESOLVED", "REJECTED"}
 

@router.post("/{complaint_id}", response_model=ResolveHistoryOut, status_code=201)
def resolve_complaint(complaint_id: int, payload: ResolveComplaint, db: Session = Depends(get_db)):
    status = payload.resolution_status.upper()
    if status not in ALLOWED_RESOLUTIONS:
        raise HTTPException(status_code=400, detail="Resolution status must be RESOLVED or REJECTED.")

    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found.")
    if complaint.status in ALLOWED_RESOLUTIONS:
        raise HTTPException(status_code=400, detail="This complaint is already closed.")

    resolver = db.query(User).filter(User.id == payload.resolver_id).first()
    if not resolver or resolver.role.upper() == "STUDENT":
        raise HTTPException(status_code=400, detail="Resolver must be a staff member.")

    if payload.meeting_id is not None:
        meeting = db.query(Meeting).filter(
            Meeting.id == payload.meeting_id,
            Meeting.complaint_id == complaint_id
        ).first()
        if not meeting:
            raise HTTPException(status_code=400, detail="Meeting does not belong to this complaint.")

    history = ComplaintResolveHistory(
        student_id=complaint.user_id,
        complaint_id=complaint.id,
        resolver_id=payload.resolver_id,
        meeting_id=payload.meeting_id,
        resolution_status=status,
        resolution_note=payload.resolution_note,
    )
    complaint.status = status
    db.add(history)
    db.commit()
    db.refresh(history)
    return history


@router.get("/", response_model=list[ResolveHistoryOut])
def list_resolution_history(complaint_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(ComplaintResolveHistory)
    if complaint_id is not None:
        query = query.filter(ComplaintResolveHistory.complaint_id == complaint_id)
    return query.order_by(ComplaintResolveHistory.id.desc()).all()
