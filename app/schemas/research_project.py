from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


# Class này chứa field dùng chung của đề tài (tên, mô tả)
class ResearchProjectBase(BaseModel):
    name: str
    description: Optional[str] = None


# Class này dùng khi TẠO đề tài mới
class ResearchProjectCreate(ResearchProjectBase):
    owner_id: int


# Class này dùng khi SỬA đề tài
class ResearchProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


# Class này dùng khi TRẢ đề tài ra API
class ResearchProjectResponse(ResearchProjectBase):
    id: int
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Class này chứa field dùng chung của thành viên đề tài
class ResearchMemberBase(BaseModel):
    project_id: int
    user_id: int
    role: str  # OWNER hoặc MEMBER


# Class này dùng khi THÊM thành viên vào đề tài
class ResearchMemberCreate(ResearchMemberBase):
    pass


# Class này dùng khi TRẢ thành viên ra API
class ResearchMemberResponse(ResearchMemberBase):
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)
