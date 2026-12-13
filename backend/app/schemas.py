from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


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
    user_id: Optional[int] = None
    category_id: Optional[int] = None
    is_anonymous: bool = False
    description: str = Field(min_length=5)
    ref_id: Optional[str] = None


class ComplaintAssign(BaseModel):
    assigned_role: str
    assignee_id: int


class ComplaintStatusUpdate(BaseModel):
    status: str


class ComplaintOut(BaseModel):
    id: int
    user_id: Optional[int] = None
    category_id: Optional[int] = None
    category_name: Optional[str] = None
    is_anonymous: bool = False
    description: str
    status: str
    ref_id: str
    assigned_role: Optional[str] = None
    assignee_id: Optional[int] = None
    student_name: Optional[str] = None
    assignee_name: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class MeetingCreate(BaseModel):
    complaint_id: int
    starts_at: datetime
    ends_at: datetime
    assignee_id: int
    notes: Optional[str] = None


class MeetingNotesUpdate(BaseModel):
    notes: str = Field(min_length=1)


class MeetingOut(BaseModel):
    id: int
    complaint_id: int
    starts_at: datetime
    ends_at: datetime
    assignee_id: int
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)


class ResolveComplaint(BaseModel):
    resolver_id: int
    resolution_status: str = "RESOLVED"
    resolution_note: str = Field(min_length=3)
    meeting_id: Optional[int] = None


class ResolveHistoryOut(BaseModel):
    id: int
    student_id: Optional[int] = None
    complaint_id: int
    resolver_id: int
    meeting_id: Optional[int] = None
    resolution_status: str
    resolution_note: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)


class StudentCreate(BaseModel):
    name: str = Field(min_length=3)
    reg_no: str = Field(min_length=3)
    email: str
    password: str = Field(min_length=8, max_length=50)


class StudentAccountOut(BaseModel):
    id: int
    role: str
    reg_no: Optional[str] = None
    name: str
    email: Optional[str] = None
    must_change_password: bool
    model_config = ConfigDict(from_attributes=True)


class StudentUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3)
    reg_no: Optional[str] = Field(default=None, min_length=3)


class LoginRequest(BaseModel):
    email: str
    password: str


class ChangePasswordRequest(BaseModel):
    email: str
    old_password: str
    new_password: str = Field(min_length=8, max_length=50)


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
