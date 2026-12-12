from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, func
from sqlalchemy.orm import relationship
from .database import Base


class TimestampMixin:
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(String(30), nullable=False)
    reg_no = Column(String(50), nullable=True)
    name = Column(String(150), nullable=False)
    email = Column(String(150), nullable=True, unique=True)
    password_hash = Column(String(255), nullable=True)
    must_change_password = Column(Boolean, nullable=False, default=True)
    auth_token = Column(String(64), nullable=True)


class ComplaintCategory(TimestampMixin, Base):
    __tablename__ = "complaint_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=True)

    complaints = relationship("Complaint", back_populates="category")


class Complaint(TimestampMixin, Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    category_id = Column(Integer, ForeignKey("complaint_categories.id"), nullable=True)
    description = Column(Text, nullable=False)
    status = Column(String(30), nullable=False, default="PENDING")
    ref_id = Column(String(40), nullable=True, unique=True)
    is_anonymous = Column(Boolean, nullable=False, default=False)
    assigned_role = Column(String(30), nullable=True)
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    student = relationship("User", foreign_keys=[user_id])
    category = relationship("ComplaintCategory", back_populates="complaints")
    assignee = relationship("User", foreign_keys=[assignee_id])


class Meeting(TimestampMixin, Base):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    starts_at = Column(DateTime, nullable=False)
    ends_at = Column(DateTime, nullable=False)
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    notes = Column(Text, nullable=True)

    complaint = relationship("Complaint")
    assignee = relationship("User")


class ComplaintResolveHistory(TimestampMixin, Base):
    __tablename__ = "complaint_resolve_history"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    resolver_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=True)
    resolution_status = Column(String(30), nullable=False, default="RESOLVED")
    resolution_note = Column(Text, nullable=False)

    complaint = relationship("Complaint")
    student = relationship("User", foreign_keys=[student_id])
    resolver = relationship("User", foreign_keys=[resolver_id])
    meeting = relationship("Meeting")
