from datetime import date, datetime
from typing import Annotated, Optional
from pydantic import AfterValidator, BaseModel, Field, ConfigDict


# characters that take no space on the screen (zero-width spaces and joiners)
INVISIBLE = "\u200b\u200c\u200d\u200e\u200f\u2060\ufeff"


# a name must be on one line and have at least 3 characters you can see
def check_name(value):
    value = value.strip()
    if any(ch in value for ch in "\r\n\t"):
        raise ValueError("A name must be on one line.")
    visible = "".join(ch for ch in value if ch not in INVISIBLE and not ch.isspace())
    if len(visible) < 3:
        raise ValueError("A name needs at least 3 visible characters.")
    return value


# a password needs a letter and a number, so 8 spaces or "aaaaaaaa" are refused
def check_password_rules(value):
    if not any(ch.isalpha() for ch in value) or not any(ch.isdigit() for ch in value):
        raise ValueError("A password needs at least one letter and one number.")
    return value


Name = Annotated[str, Field(min_length=3, max_length=150), AfterValidator(check_name)]
NewPassword = Annotated[str, Field(min_length=8, max_length=50), AfterValidator(check_password_rules)]


class UserOut(BaseModel):
    id: int
    role: str
    reg_no: Optional[str] = None
    name: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)


class CategoryOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)


class ComplaintCreate(BaseModel):
    # spaces at the start and end are removed before the length is checked
    model_config = ConfigDict(str_strip_whitespace=True)
    category_id: int
    description: str = Field(min_length=5, max_length=2000)


class ComplaintOut(BaseModel):
    id: int
    user_id: Optional[int] = None
    category_id: Optional[int] = None
    category_name: Optional[str] = None
    description: str
    status: str
    ref_id: str
    assignee_id: Optional[int] = None
    student_name: Optional[str] = None
    assignee_name: Optional[str] = None
    resolution_note: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ResolveComplaint(BaseModel):
    # spaces at the start and end are removed before the length is checked
    model_config = ConfigDict(str_strip_whitespace=True)
    resolution_note: str = Field(min_length=3, max_length=2000)


class StudentCreate(BaseModel):
    name: Name
    reg_no: str = Field(min_length=3, max_length=50)
    email: str = Field(max_length=150)
    password: NewPassword


class StudentAccountOut(BaseModel):
    id: int
    role: str
    reg_no: Optional[str] = None
    name: str
    email: Optional[str] = None
    must_change_password: bool
    model_config = ConfigDict(from_attributes=True)


class StudentUpdate(BaseModel):
    name: Optional[Name] = None
    reg_no: Optional[str] = Field(default=None, min_length=3, max_length=50)


class SubAdminCreate(BaseModel):
    name: Name
    email: str = Field(max_length=150)
    password: NewPassword
    role: str


class SubAdminUpdate(BaseModel):
    name: Optional[Name] = None
    email: Optional[str] = Field(default=None, max_length=150)
    role: Optional[str] = None



class LoginRequest(BaseModel):
    email: str
    password: str


class ChangePasswordRequest(BaseModel):
    email: str
    old_password: str
    new_password: NewPassword


#This means everything in StudentAccountOut and the token
class LoginOut(StudentAccountOut):
    auth_token: str


class ComplaintLimitOut(BaseModel):
    limit: int
    used: int
    remaining: int


class StudentSummaryOut(BaseModel):
    total: int
    by_status: dict[str, int]
    limit: int
    used: int
    remaining: int



class ResetPasswordRequest(BaseModel):
    new_password: NewPassword


# Member 4: categories, user management and dashboard
class CategoryUpdate(BaseModel):
    # spaces at the start and end are removed before the length is checked
    model_config = ConfigDict(str_strip_whitespace=True)
    description: str = Field(min_length=3, max_length=500)


class ManagedUserOut(BaseModel):
    id: int
    role: str
    reg_no: Optional[str] = None
    name: str
    email: Optional[str] = None
    is_active: bool
    model_config = ConfigDict(from_attributes=True)


class CategoryCountOut(BaseModel):
    name: str
    counts: dict[str, int]
    total: int


class DashboardOut(BaseModel):
    total: int
    by_status: dict[str, int]
    by_category: list[CategoryCountOut]
    role_holders: list[ManagedUserOut]


# Member 5: analytics for the super admin
class CategoryTimeOut(BaseModel):
    name: str
    total: int                       # complaints in this category
    resolved: int                    # of them, how many were resolved
    average_hours: Optional[float]   # average time to resolve, empty when none is resolved yet


class StaffWorkOut(BaseModel):
    name: str
    role: str
    is_active: bool
    taken_now: int                   # taken and not closed yet
    resolved: int
    rejected: int
    average_hours: Optional[float]   # average time from sending to resolving, for the ones this person resolved


class AnalyticsOut(BaseModel):
    total: int
    by_status: dict[str, int]
    resolved_count: int
    average_hours: Optional[float]
    by_category: list[CategoryTimeOut]
    staff_work: list[StaffWorkOut]


# Member 5: a report of the complaints sent in a date range
class ReportOut(BaseModel):
    start: date
    end: date
    category_name: Optional[str]     # empty means all categories
    total: int
    by_status: dict[str, int]
    complaints: list[ComplaintOut]


# Member 5: notifications
class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    complaint_id: int
    message: str
    is_read: bool
    created_at: datetime


class NotificationListOut(BaseModel):
    unread: int                      # how many are not read yet
    notifications: list[NotificationOut]
