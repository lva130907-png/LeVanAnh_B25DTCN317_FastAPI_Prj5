# Xử lý nghiệp vụ đăng ký / đăng nhập 
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, ForbiddenError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin


def register_user(db: Session, data: UserCreate) -> User:
    """Tạo tài khoản mới"""
    existed = db.query(User).filter(User.email == data.email).first()
    if existed:
        raise BadRequestError("Email da duoc su dung")

    user = User(
        email=data.email,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        role="USER", 
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login_user(db: Session, data: UserLogin) -> str:
    """Kiểm tra email/password"""
    user = db.query(User).filter(User.email == data.email).first()

    if user is None or not verify_password(data.password, user.password_hash):
        raise UnauthorizedError("Email hoac mat khau khong dung")

    if not user.is_active:
        raise ForbiddenError("Tai khoan da bi khoa")

    return create_access_token(user.id)