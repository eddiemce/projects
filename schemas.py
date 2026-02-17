from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class MemberBase(BaseModel):
    first_name: str = Field(..., max_length=100)
    last_name: str = Field(..., max_length=100)
    email: EmailStr
    phone: Optional[str] = None
    status: str = Field(default="active", max_length=50)
    membership_type: Optional[str] = Field(default=None, max_length=100)
    tags: Optional[str] = None
    notes: Optional[str] = None


class MemberCreate(MemberBase):
    pass


class MemberUpdate(BaseModel):
    first_name: Optional[str] = Field(default=None, max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    phone: Optional[str] = None
    status: Optional[str] = Field(default=None, max_length=50)
    membership_type: Optional[str] = Field(default=None, max_length=100)
    tags: Optional[str] = None
    notes: Optional[str] = None


class Member(MemberBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

