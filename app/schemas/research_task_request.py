# Schema PHỤ cho API nhiệm vụ (file schema cũ không sửa).
# Dùng khi nhận JSON từ client.
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


# Class này dùng khi TẠO nhiệm vụ. project_id lấy từ URL, không lấy từ body.
class TaskCreateIn(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: Optional[str] = "MEDIUM"  # LOW, MEDIUM, HIGH
    status: Optional[str] = "TODO"  # TODO, IN_PROGRESS, DONE
    assignee_id: Optional[int] = None  # người được giao, phải là thành viên đề tài


# Class này dùng khi SỬA nhiệm vụ (PATCH). Field nào không gửi thì giữ nguyên.
class TaskUpdateIn(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    assignee_id: Optional[int] = None
