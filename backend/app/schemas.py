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
    resolution_note: str = Field(min_length=3)


class StudentCreate(BaseModel):
    name: str = Field(min_length=3, max_length=150)
    reg_no: str = Field(min_length=3, max_length=50)
    email: str = Field(max_length=150)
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
    name: Optional[str] = Field(default=None, min_length=3, max_length=150)
    reg_no: Optional[str] = Field(default=None, min_length=3, max_length=50)


class SubAdminCreate(BaseModel):
    name: str = Field(min_length=3, max_length=150)
    email: str = Field(max_length=150)
    password: str = Field(min_length=8, max_length=50)
    role: str


class SubAdminUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=150)
    email: Optional[str] = Field(default=None, max_length=150)
    role: Optional[str] = None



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



class ResetPasswordRequest(BaseModel):
    new_password: str = Field(min_length=8, max_length=50)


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
