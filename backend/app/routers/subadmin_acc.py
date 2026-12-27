import re
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import SubAdminCreate, SubAdminUpdate, StudentAccountOut
from .auth import require_role, hash_password
from .user_management import release_taken_complaints

router = APIRouter(prefix="/accounts/subadmins", tags=["Sub Admin Accounts"])

# the three sub admin roles (the super admin is ADMIN and is also the discipline admin)
SUB_ADMIN_ROLES = ["FOCAL", "GENERAL", "EXAM"]


# any email is allowed for a sub admin, we only check that it looks like an email:
# letters, numbers and . _ % + - before the @, and a domain like uet.edu.pk after it
EMAIL_PATTERN = re.compile(r"^[a-z0-9_%+-]+(\.[a-z0-9_%+-]+)*@[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*\.[a-z]{2,}$")


def clean_email(email):
    email = email.strip().lower()
    if not EMAIL_PATTERN.match(email):
        raise HTTPException(status_code=400, detail="Enter a valid email.")
    return email


def clean_role(role):
    role = role.strip().upper()
    if role not in SUB_ADMIN_ROLES:
        raise HTTPException(status_code=400, detail="Role must be FOCAL, GENERAL or EXAM.")
    return role


# super admin creates a sub admin with one role
@router.post("", response_model=StudentAccountOut, status_code=201)
def create_subadmin(payload: SubAdminCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role("ADMIN"))):
    email = clean_email(payload.email)
    role = clean_role(payload.role)

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="This email is already used.")

    subadmin = User(
        role=role,
        name=payload.name,
        email=email,
        password_hash=hash_password(payload.password),
        must_change_password=True,
    )
    db.add(subadmin)
    try:
        db.commit()
    except IntegrityError:
        # two requests with the same email at the same moment
        db.rollback()
        raise HTTPException(status_code=400, detail="This email is already used.")
    db.refresh(subadmin)
    return subadmin


# super admin sees all sub admins
@router.get("", response_model=list[StudentAccountOut])
def list_subadmins(db: Session = Depends(get_db), current_user: User = Depends(require_role("ADMIN"))):
    return db.query(User).filter(User.role.in_(SUB_ADMIN_ROLES)).order_by(User.id).all()


# super admin edits a sub admin's name, email or role
@router.patch("/{subadmin_id}", response_model=StudentAccountOut)
def update_subadmin(subadmin_id: int, payload: SubAdminUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_role("ADMIN"))):
    subadmin = db.query(User).filter(User.id == subadmin_id, User.role.in_(SUB_ADMIN_ROLES)).first()
    if not subadmin:
        raise HTTPException(status_code=404, detail="Sub admin not found.")

    if payload.name is None and payload.email is None and payload.role is None:
        raise HTTPException(status_code=400, detail="Send a name, email or role to change.")

    if payload.name is not None:
        subadmin.name = payload.name

    if payload.email is not None:
        email = clean_email(payload.email)
        used = db.query(User).filter(User.email == email, User.id != subadmin_id).first()
        if used:
            raise HTTPException(status_code=400, detail="This email is already used.")
        # the page always sends the email, so only a really new one signs the person out
        if email != subadmin.email:
            subadmin.email = email
            # the old email's sessions stop working
            subadmin.auth_token = None

    if payload.role is not None:
        new_role = clean_role(payload.role)
        if new_role != subadmin.role:
            # with a new role this person cannot close the complaints of the old category,
            # so those complaints go back to the shared list of that category
            release_taken_complaints(db, subadmin.id)
            subadmin.role = new_role

    db.commit()
    db.refresh(subadmin)
    return subadmin