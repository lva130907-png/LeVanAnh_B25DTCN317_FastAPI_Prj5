# Schema dùng cho Swagger: mô tả JSON lỗi / JSON thành công đơn giản.
from typing import List

from pydantic import BaseModel

from app.schemas.research_task import ResearchTaskResponse


# Class này mô tả JSON khi API báo lỗi (400/401/403/404)
class ErrorResponse(BaseModel):
    success: bool = False
    message: str


# Class này mô tả JSON khi xóa thành công
class MessageResponse(BaseModel):
    success: bool = True
    message: str


# Class này mô tả JSON danh sách nhiệm vụ (có phân trang)
class TaskListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: List[ResearchTaskResponse]
