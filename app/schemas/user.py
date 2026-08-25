from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# Class này chứa các field dùng chung của User (email, tên, role)
class UserBase(BaseModel):
    email: str
    full_name: str
    role: str = "USER"  # USER hoặc ADMIN


# Class này dùng khi ĐĂNG KÝ: nhận dữ liệu từ client (có thêm password)
class UserCreate(UserBase):
    password: str = Field(min_length=6)


# Class này dùng khi SỬA user 
class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


# Class này dùng khi TRẢ USER ra API không có password_hash
class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Class này dùng khi ĐĂNG NHẬP: client gửi email + password
class UserLogin(BaseModel):
    email: str
    password: str


# Class này dùng khi login thành công: trả JWT cho client
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
