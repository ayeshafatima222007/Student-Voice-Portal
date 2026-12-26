import secrets
import threading
import time
import bcrypt
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import StudentAccountOut, LoginRequest, ChangePasswordRequest, LoginOut

router = APIRouter(prefix="/auth", tags=["Authentication"])

# wrong password limits (kept in memory, so a backend restart clears them):
# - 5 wrong tries for one email from one computer block that email on that computer for 10 minutes.
#   Someone else cannot lock you out, because your own computer has its own count.
# - 100 wrong tries from one computer, for any emails, block that computer for 10 minutes.
#   This stops one person from guessing many accounts and slowing the server down.
#   It is high because a whole campus Wi-Fi can share one address.
# A "computer" is the IP address. Behind a proxy, the proxy must pass the real address.
MAX_WRONG_TRIES = 5
MAX_WRONG_TRIES_PER_IP = 100
BLOCK_SECONDS = 10 * 60
wrong_tries = {}      # (email, ip) -> [number of wrong tries, time of the first one]
wrong_tries_ip = {}   # ip -> [number of wrong tries, time of the first one]
# sign-ins run at the same time in several threads, so only one may change the tables at a time
tries_lock = threading.Lock()


def client_ip(request):
    return request.client.host if request.client else "unknown"


def too_many(table, key, limit):
    entry = table.get(key)
    if not entry:
        return False
    tries, first_time = entry
    if time.time() - first_time > BLOCK_SECONDS:
        table.pop(key, None)
        return False
    return tries >= limit


def forget_old_entries(table):
    # so the tables do not grow forever when someone tries thousands of emails
    if len(table) > 10000:
        now = time.time()
        for key in [k for k, (n, first) in table.items() if now - first > BLOCK_SECONDS]:
            table.pop(key, None)


def count_one(table, key):
    entry = table.get(key)
    if entry and time.time() - entry[1] <= BLOCK_SECONDS:
        entry[0] += 1
    else:
        forget_old_entries(table)
        table[key] = [1, time.time()]


# every try is counted BEFORE the password is checked, in one step with the block check.
# Checking a password takes about 0.3 s, so if we counted only afterwards,
# 50 guesses sent at the same moment would all pass the check before any was counted.
def start_try(email, ip):
    with tries_lock:
        blocked = too_many(wrong_tries_ip, ip, MAX_WRONG_TRIES_PER_IP) or too_many(wrong_tries, (email, ip), MAX_WRONG_TRIES)
        if not blocked:
            count_one(wrong_tries, (email, ip))
            count_one(wrong_tries_ip, ip)
    if blocked:
        raise HTTPException(status_code=429, detail="Too many wrong tries. Try again in 10 minutes.")


# the password was right: this try was not a wrong one after all
def forget_wrong_tries(email, ip):
    with tries_lock:
        wrong_tries.pop((email, ip), None)
        entry = wrong_tries_ip.get(ip)
        if entry and entry[0] > 0:
            entry[0] -= 1


# a token stops working after 12 hours, then the person signs in again.
# The time it was made is written at the start of the token, so no new column is needed:
# "1766669000-<52 random letters and numbers>" (63 characters, the column holds 64)
TOKEN_HOURS = 12


def new_token():
    return f"{int(time.time())}-{secrets.token_hex(26)}"


def token_expired(token):
    made, dash, rest = token.partition("-")
    if not dash or not made.isdigit():
        # a token from before this change
        return True
    return time.time() - int(made) > TOKEN_HOURS * 3600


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
    if token_expired(token):
        raise HTTPException(status_code=401, detail="Your session has ended. Please sign in again.")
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
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    ip = client_ip(request)
    start_try(email, ip)
    user = db.query(User).filter(User.email == email).first()

    if not user or not user.password_hash:
        check_password(payload.password, FAKE_HASH)
        raise HTTPException(status_code=401, detail="Wrong email or password.")

    if not check_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Wrong email or password.")

    forget_wrong_tries(email, ip)
    check_active(user)
    user.auth_token = new_token()
    db.commit()
    db.refresh(user)
    return user

#allow student to change their password
@router.post("/change-password", response_model=LoginOut)
def change_password(payload: ChangePasswordRequest, request: Request, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    ip = client_ip(request)
    start_try(email, ip)
    user = db.query(User).filter(User.email == email).first()

    if not user or not user.password_hash:
        check_password(payload.old_password, FAKE_HASH)
        raise HTTPException(status_code=401, detail="Wrong email or password.")

    if not check_password(payload.old_password, user.password_hash):
        raise HTTPException(status_code=401, detail="Wrong email or password.")

    forget_wrong_tries(email, ip)
    check_active(user)

    if payload.new_password == payload.old_password:
        raise HTTPException(status_code=400, detail="New password must be different.")

    user.password_hash = hash_password(payload.new_password)
    user.must_change_password = False
    # a new token signs out every old session of this person
    user.auth_token = new_token()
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