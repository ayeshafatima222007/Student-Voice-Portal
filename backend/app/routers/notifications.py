from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from ..database import engine, get_db
from ..models import Notification, User
from ..schemas import NotificationListOut, NotificationOut
from .auth import get_current_user

# Member 5 (Luqman): notifications.
# - A new complaint: everyone who handles that category gets a notification.
# - A complaint is taken, resolved or rejected: the student gets a notification.
# Each person sees only their own notifications, and can mark them as read.
router = APIRouter(prefix="/notifications", tags=["Notifications"])

# the newest notifications we send to the page (older ones stay in the database)
MAX_SHOWN = 100

# the same table is in schema.sql. ON DELETE CASCADE: when a user or a complaint is deleted,
# their notifications are deleted too, so the delete never fails because of them.
NOTIFICATIONS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS notifications (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id INT UNSIGNED NOT NULL,
  complaint_id INT UNSIGNED NOT NULL,
  message VARCHAR(255) NOT NULL,
  is_read BOOLEAN NOT NULL DEFAULT FALSE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_notifications_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_notifications_complaint FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE
)
"""


# main.py calls this when the backend starts, so nobody has to run the SQL by hand.
# "IF NOT EXISTS" means it does nothing when the table is already there.
def create_notifications_table():
    with engine.begin() as connection:
        connection.execute(text(NOTIFICATIONS_TABLE_SQL))


# ---- used by the complaint code (complaints.py and resolutions.py) ----
# These only add the notifications. The code that calls them saves everything with db.commit().

# tell everyone with this role about a complaint, for example all Exam admins.
# Suspended people are skipped.
def notify_role(db, role, complaint_id, message):
    people = db.query(User).filter(User.role == role, User.is_active == True).all()
    for person in people:
        # [:255] keeps the text inside the column, even with a very long name
        db.add(Notification(user_id=person.id, complaint_id=complaint_id, message=message[:255]))


# tell the student who sent the complaint. A deleted student (user_id is empty) is skipped.
def notify_student(db, complaint, message):
    if complaint.user_id:
        db.add(Notification(user_id=complaint.user_id, complaint_id=complaint.id, message=message[:255]))


# ---- what the pages use ----

# the signed-in person's notifications, newest first, and how many are unread
@router.get("", response_model=NotificationListOut)
def my_notifications(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    mine = db.query(Notification).filter(Notification.user_id == current_user.id)
    unread = mine.filter(Notification.is_read == False).count()
    newest = mine.order_by(Notification.id.desc()).limit(MAX_SHOWN).all()
    return {"unread": unread, "notifications": newest}


# mark one notification as read (only your own)
@router.patch("/{notification_id}/read", response_model=NotificationOut)
def mark_read(notification_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    item = (
        db.query(Notification)
        .filter(Notification.id == notification_id, Notification.user_id == current_user.id)
        .first()
    )
    # someone else's notification looks the same as a missing one, so nobody can guess ids
    if not item:
        raise HTTPException(status_code=404, detail="Notification not found.")
    item.is_read = True
    db.commit()
    db.refresh(item)
    return item


# mark all of your notifications as read
@router.patch("/read-all")
def mark_all_read(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    changed = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id, Notification.is_read == False)
        .update({"is_read": True}, synchronize_session=False)
    )
    db.commit()
    return {"message": f"Marked {changed} as read."}
