# File này chứa dependency: lấy user từ JWT + kiểm tra quyền ADMIN.
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.database import get_db
from app.models.user import User

security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    """Đọc JWT trên header Authorization -> tìm user trong DB"""
    if not credentials:
        raise UnauthorizedError(
            "Chua gui token. Bam Authorize tren Swagger va dan access_token"
        )

    token = credentials.credentials

    user_id = decode_access_token(token)
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise UnauthorizedError("Token khong hop le")

    if not user.is_active:
        raise ForbiddenError("Tai khoan da bi khoa")

    return user


def require_admin(current_user: User = Depends(get_current_user)):
    """Chặn user thường, ADMIN đi tiếp"""
    if current_user.role != "ADMIN":
        raise ForbiddenError("Chi ADMIN moi duoc dung chuc nang nay")
    return current_user