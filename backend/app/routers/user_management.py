from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, ComplaintResolveHistory, User
from ..schemas import ManagedUserOut
from .auth import require_role

router = APIRouter(prefix="/accounts", tags=["User Management"])

# the super admin (ADMIN) is not in this list, so nobody can suspend or delete that account here
MANAGED_ROLES = ["STUDENT", "FOCAL", "GENERAL", "EXAM"]


# a complaint this person had taken but not closed goes back to the shared list,
# so the other staff of that category can take it
def release_taken_complaints(db, user_id):
    return db.query(Complaint).filter(Complaint.assignee_id == user_id, Complaint.status == "IN_REVIEW").update(
        {"status": "PENDING", "assignee_id": None}, synchronize_session=False
    )


# find one student or sub admin
def get_managed_user(db, user_id):
    user = db.query(User).filter(User.id == user_id, User.role.in_(MANAGED_ROLES)).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    return user


# super admin sees all students and sub admins
@router.get("", response_model=list[ManagedUserOut])
def list_managed_users(db: Session = Depends(get_db), current_user: User = Depends(require_role("ADMIN"))):
    return db.query(User).filter(User.role.in_(MANAGED_ROLES)).order_by(User.id).all()


# super admin suspends a user, so this person cannot sign in
@router.patch("/{user_id}/suspend", response_model=ManagedUserOut)
def suspend_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role("ADMIN"))):
    user = get_managed_user(db, user_id)
    user.is_active = False
    # clear the token so the person is signed out everywhere
    user.auth_token = None
    # a suspended person cannot close the complaints they took
    release_taken_complaints(db, user.id)
    db.commit()
    db.refresh(user)
    return user


# super admin lets a suspended user sign in again
@router.patch("/{user_id}/activate", response_model=ManagedUserOut)
def activate_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role("ADMIN"))):
    user = get_managed_user(db, user_id)
    user.is_active = True
    db.commit()
    db.refresh(user)
    return user


# super admin deletes a user, but the complaint records stay
@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role("ADMIN"))):
    user = get_managed_user(db, user_id)
    name = user.name

    # the history must keep the name of the person who closed a complaint
    closed = db.query(ComplaintResolveHistory).filter(ComplaintResolveHistory.resolver_id == user.id).first()
    if closed:
        raise HTTPException(status_code=400, detail="This person has closed complaints. Suspend the account instead.")

    # a complaint this person had taken goes back to the shared list
    release_taken_complaints(db, user.id)
    db.query(Complaint).filter(Complaint.assignee_id == user.id).update(
        {"assignee_id": None}, synchronize_session=False
    )

    # keep the complaints and the history of a student, only without the student
    db.query(Complaint).filter(Complaint.user_id == user.id).update(
        {"user_id": None}, synchronize_session=False
    )
    db.query(ComplaintResolveHistory).filter(ComplaintResolveHistory.student_id == user.id).update(
        {"student_id": None}, synchronize_session=False
    )

    db.delete(user)
    db.commit()
    return {"message": f"{name} was deleted. The complaint records are kept."}
