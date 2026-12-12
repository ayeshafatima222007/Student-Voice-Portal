from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import StudentCreate, StudentAccountOut, StudentUpdate
from .auth import get_current_user, hash_password

router = APIRouter(prefix="/accounts/students", tags=["Student Accounts"])

STUDENT_EMAIL_END = "@student.uet.edu.pk"


# admin creates a student account
@router.post("", response_model=StudentAccountOut, status_code=201)
def create_student(payload: StudentCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Only the admin can create accounts.")

    email = payload.email.strip().lower()

    if not email.endswith(STUDENT_EMAIL_END) or email == STUDENT_EMAIL_END:
        raise HTTPException(status_code=400, detail="Use a @student.uet.edu.pk email.")

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status_code=400, detail="This email is already used.")

    student = User(
        role="STUDENT",
        name=payload.name,
        reg_no=payload.reg_no,
        email=email,
        password_hash=hash_password(payload.password),
        must_change_password=True,
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


# admin sees all students
@router.get("", response_model=list[StudentAccountOut])
def list_students(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Only the admin can see this list.")
    return db.query(User).filter(User.role == "STUDENT").order_by(User.id).all()

# admin edits a student's name or registration number
@router.patch("/{student_id}", response_model=StudentAccountOut)
def update_student(student_id: int, payload: StudentUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Only the admin can edit accounts.")

    student = db.query(User).filter(User.id == student_id, User.role == "STUDENT").first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")

    if payload.name is None and payload.reg_no is None:
        raise HTTPException(status_code=400, detail="Send a name or a reg_no to change.")

    if payload.name is not None:
        student.name = payload.name
    if payload.reg_no is not None:
        student.reg_no = payload.reg_no

    db.commit()
    db.refresh(student)
    return student