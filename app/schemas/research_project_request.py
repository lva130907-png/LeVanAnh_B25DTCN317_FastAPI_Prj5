# Các class schema PHỤ cho API đề tài (file schema cũ không sửa).
# Dùng khi nhận JSON từ client: tạo đề tài, thêm thành viên.
from typing import Optional

from pydantic import BaseModel


# Class này dùng khi TẠO đề tài: client chỉ gửi tên + mô tả.
# owner_id không lấy từ client — lấy từ user đang đăng nhập.
class ProjectCreateIn(BaseModel):
    name: str
    description: Optional[str] = None


# Class này dùng khi SỬA đề tài (PUT / PATCH). Field nào không gửi thì giữ nguyên.
class ProjectUpdateIn(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


# Class này dùng khi OWNER thêm thành viên vào đề tài.
class AddMemberIn(BaseModel):
    user_id: int
