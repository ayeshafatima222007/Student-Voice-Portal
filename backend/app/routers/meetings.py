from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Meeting, Complaint, User
from ..schemas import MeetingCreate, MeetingNotesUpdate, MeetingOut

router = APIRouter(prefix="/meetings", tags=["Meetings"])


@router.get("/", response_model=list[MeetingOut])
def list_meetings(
    complaint_id: int | None = None,
    assignee_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Meeting)
    if complaint_id is not None:
        query = query.filter(Meeting.complaint_id == complaint_id)
    if assignee_id is not None:
        query = query.filter(Meeting.assignee_id == assignee_id)
    return query.order_by(Meeting.starts_at.asc()).all()


@router.post("/", response_model=MeetingOut, status_code=201)
def create_meeting(payload: MeetingCreate, db: Session = Depends(get_db)):
    complaint = db.query(Complaint).filter(Complaint.id == payload.complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found.")
    staff = db.query(User).filter(User.id == payload.assignee_id).first()
    if not staff or staff.role.upper() in {"STUDENT", "ADMIN"}:
        raise HTTPException(status_code=400, detail="Meeting must be assigned to a staff member.")
    if payload.ends_at <= payload.starts_at:
        raise HTTPException(status_code=400, detail="Meeting end time must be after start time.")

    meeting = Meeting(**payload.model_dump())
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    return meeting


@router.patch("/{meeting_id}/notes", response_model=MeetingOut)
def update_meeting_notes(meeting_id: int, payload: MeetingNotesUpdate, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found.")
    meeting.notes = payload.notes
    db.commit()
    db.refresh(meeting)
    return meeting
