import secrets
import time
import bcrypt
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import StudentAccountOut, LoginRequest, ChangePasswordRequest, LoginOut

router = APIRouter(prefix="/auth", tags=["Authentication"])

# wrong password limit: 5 wrong tries block that email for 10 minutes
# (kept in memory, so a backend restart clears it)
MAX_WRONG_TRIES = 5
BLOCK_SECONDS = 10 * 60
wrong_tries = {}   # email -> [number of wrong tries, time of the first one]


def check_not_blocked(email):
    entry = wrong_tries.get(email)
    if not entry:
        return
    tries, first_time = entry
    if time.time() - first_time > BLOCK_SECONDS:
        del wrong_tries[email]
    elif tries >= MAX_WRONG_TRIES:
        raise HTTPException(status_code=429, detail="Too many wrong tries. Try again in 10 minutes.")


def add_wrong_try(email):
    entry = wrong_tries.get(email)
    if entry:
        entry[0] += 1
    else:
        wrong_tries[email] = [1, time.time()]


def hash_password(password):
    password_bytes = password.encode("utf-8")
    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed.decode("utf-8")


def check_password(password, password_hash):
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


# used when the email has no account, so the answer takes the same time as a wrong password
FAKE_HASH = hash_password("not-a-real-password")


# a suspended person cannot sign in or use the portal
def check_active(user):
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Your account is suspended.")


# find who is calling, using the token (used by /me and /logout, which work even with a temporary password)
def find_signed_in_user(token: str = Header(default=""), db: Session = Depends(get_db)):
    user = None
    if token:
        user = db.query(User).filter(User.auth_token == token).first()
    if not user:
        raise HTTPException(status_code=401, detail="Please sign in first.")
    check_active(user)
    return user


# same as above, but a person with a temporary password must change it first
def get_current_user(user: User = Depends(find_signed_in_user)):
    if user.must_change_password:
        raise HTTPException(status_code=403, detail="Change your temporary password first.")
    return user


# only let the listed roles in, for example Depends(require_role("ADMIN"))
def require_role(*roles):
    def check(current_user: User = Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(status_code=403, detail="You are not allowed to do this.")
        return current_user
    return check



#login with the provided password
@router.post("/login", response_model=LoginOut)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    check_not_blocked(email)
    user = db.query(User).filter(User.email == email).first()

    if not user or not user.password_hash:
        check_password(payload.password, FAKE_HASH)
        add_wrong_try(email)
        raise HTTPException(status_code=401, detail="Wrong email or password.")

    if not check_password(payload.password, user.password_hash):
        add_wrong_try(email)
        raise HTTPException(status_code=401, detail="Wrong email or password.")

    wrong_tries.pop(email, None)
    check_active(user)
    user.auth_token = secrets.token_hex(32)
    db.commit()
    db.refresh(user)
    return user

#allow student to change their password
@router.post("/change-password", response_model=LoginOut)
def change_password(payload: ChangePasswordRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    check_not_blocked(email)
    user = db.query(User).filter(User.email == email).first()

    if not user or not user.password_hash:
        check_password(payload.old_password, FAKE_HASH)
        add_wrong_try(email)
        raise HTTPException(status_code=401, detail="Wrong email or password.")

    if not check_password(payload.old_password, user.password_hash):
        add_wrong_try(email)
        raise HTTPException(status_code=401, detail="Wrong email or password.")

    wrong_tries.pop(email, None)
    check_active(user)

    if payload.new_password == payload.old_password:
        raise HTTPException(status_code=400, detail="New password must be different.")

    user.password_hash = hash_password(payload.new_password)
    user.must_change_password = False
    # a new token signs out every old session of this person
    user.auth_token = secrets.token_hex(32)
    db.commit()
    db.refresh(user)
    return user

# sign out
@router.post("/logout")
def logout(db: Session = Depends(get_db), current_user: User = Depends(find_signed_in_user)):
    current_user.auth_token = None
    db.commit()
    return {"message": "Signed out."}

# the signed-in person sees their own profile
@router.get("/me", response_model=StudentAccountOut)
def my_profile(current_user: User = Depends(find_signed_in_user)):
    return current_user