from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import ResetPasswordRequest
from .auth import hash_password, require_role

router = APIRouter(prefix="/accounts", tags=["Password Reset"])


# super admin sets a new temporary password for a person who forgot theirs
@router.patch("/{user_id}/reset-password")
def reset_password(user_id: int, payload: ResetPasswordRequest, db: Session = Depends(get_db), current_user: User = Depends(require_role("ADMIN"))):
    user = db.query(User).filter(User.id == user_id).first()

    # the super admin changes their own password with Change password, not here
    if not user or user.id == current_user.id:
        raise HTTPException(status_code=404, detail="User not found.")

    user.password_hash = hash_password(payload.new_password)
    user.must_change_password = True
    # clear the token so the person is signed out everywhere
    user.auth_token = None
    db.commit()
    return {"message": f"Password reset for {user.name}. They must change it after signing in."}