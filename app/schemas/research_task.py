from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


# Class này chứa field dùng chung của task (tiêu đề, mô tả, trạng thái, ...)
class ResearchTaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: str = "TODO"  # TODO, IN_PROGRESS, DONE
    priority: str = "MEDIUM"  # LOW, MEDIUM, HIGH
    due_date: Optional[datetime] = None


# Class này dùng khi TẠO task mới
class ResearchTaskCreate(ResearchTaskBase):
    project_id: int
    assignee_id: Optional[int] = None


# Class này dùng khi SỬA task
class ResearchTaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None


# Class này dùng khi TRẢ task ra API
class ResearchTaskResponse(ResearchTaskBase):
    id: int
    project_id: int
    assignee_id: Optional[int] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
