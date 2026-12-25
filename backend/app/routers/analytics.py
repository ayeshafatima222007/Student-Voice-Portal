from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Complaint, ComplaintCategory, ComplaintResolveHistory, User
from ..schemas import AnalyticsOut
from .auth import require_role
from .dashboard import STATUSES, ADMIN_ROLES

# Member 5 (Luqman): analytics for the super admin.
# It answers four questions:
#   1. How many complaints are there in each status?
#   2. How many complaints are there in each category?
#   3. How long does it take, on average, to resolve a complaint?
#   4. How much work has each sub admin done?
router = APIRouter(prefix="/analytics", tags=["Analytics"])


# the number of hours between two dates, for example 2.5
def hours_between(start, end):
    hours = (end - start).total_seconds() / 3600
    # never below 0, in case a clock was wrong
    return max(hours, 0)


# the average of a list of numbers, rounded to 1 decimal. An empty list has no average.
def average(numbers):
    if not numbers:
        return None
    return round(sum(numbers) / len(numbers), 1)


@router.get("", response_model=AnalyticsOut)
def get_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_role("ADMIN"))):
    # 1. complaints in each status, for example {"PENDING": 4, "IN_REVIEW": 2, ...}
    by_status = {status: 0 for status in STATUSES}
    status_rows = db.query(Complaint.status, func.count(Complaint.id)).group_by(Complaint.status).all()
    for status, number in status_rows:
        if status in by_status:
            by_status[status] = number

    # 2. complaints in each category, for example {1: 10, 2: 3}  (category id -> number)
    category_rows = db.query(Complaint.category_id, func.count(Complaint.id)).group_by(Complaint.category_id).all()
    complaints_in_category = dict(category_rows)

    # every closed complaint, with when it was sent and when and by whom it was closed.
    # complaint_resolve_history.created_at is the moment it was closed.
    closed_rows = (
        db.query(
            Complaint.category_id,
            Complaint.created_at,
            ComplaintResolveHistory.created_at,
            ComplaintResolveHistory.resolver_id,
            ComplaintResolveHistory.resolution_status,
        )
        .join(ComplaintResolveHistory, ComplaintResolveHistory.complaint_id == Complaint.id)
        .all()
    )

    # the people who handle complaints, and an empty score card for each of them
    staff = db.query(User).filter(User.role.in_(ADMIN_ROLES)).order_by(User.id).all()
    work = {person.id: {"resolved": 0, "rejected": 0, "hours": []} for person in staff}

    # 3. and 4. go through the closed complaints once and fill in the numbers
    categories = db.query(ComplaintCategory).order_by(ComplaintCategory.id).all()
    hours_in_category = {category.id: [] for category in categories}
    all_hours = []

    for category_id, sent_at, closed_at, resolver_id, result in closed_rows:
        if result == "RESOLVED":
            hours = hours_between(sent_at, closed_at)
            all_hours.append(hours)
            if category_id in hours_in_category:
                hours_in_category[category_id].append(hours)
            if resolver_id in work:
                work[resolver_id]["resolved"] += 1
                work[resolver_id]["hours"].append(hours)
        elif result == "REJECTED" and resolver_id in work:
            work[resolver_id]["rejected"] += 1

    by_category = []
    for category in categories:
        by_category.append({
            "name": category.name,
            "total": complaints_in_category.get(category.id, 0),
            "resolved": len(hours_in_category[category.id]),
            "average_hours": average(hours_in_category[category.id]),
        })

    # complaints whose category is missing (old data) get their own row, so the rows add up to the total
    known_ids = {category.id for category in categories}
    without_category = sum(number for category_id, number in category_rows if category_id not in known_ids)
    if without_category:
        by_category.append({"name": "No category", "total": without_category, "resolved": 0, "average_hours": None})

    # complaints each person has taken and not closed yet, for example {5: 2}  (person id -> number)
    taken_rows = (
        db.query(Complaint.assignee_id, func.count(Complaint.id))
        .filter(Complaint.status == "IN_REVIEW")
        .group_by(Complaint.assignee_id)
        .all()
    )
    taken_now = dict(taken_rows)

    staff_work = []
    for person in staff:
        staff_work.append({
            "name": person.name,
            "role": person.role,
            "is_active": person.is_active,
            "taken_now": taken_now.get(person.id, 0),
            "resolved": work[person.id]["resolved"],
            "rejected": work[person.id]["rejected"],
            "average_hours": average(work[person.id]["hours"]),
        })

    return {
        "total": sum(by_status.values()),
        "by_status": by_status,
        "resolved_count": len(all_hours),
        "average_hours": average(all_hours),
        "by_category": by_category,
        "staff_work": staff_work,
    }
