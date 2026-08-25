# File này lo 2 việc: băm mật khẩu (bcrypt) và tạo/đọc JWT
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError

from app.core.config import settings
from app.core.exceptions import BadRequestError, UnauthorizedError


def hash_password(password: str) -> str:
    """Đổi mật khẩu thường thành chuỗi hash để lưu DB. bcrypt không nhận mật khẩu > 72 byte."""
    raw = password.encode("utf-8")
    if len(raw) > 72:
        raise BadRequestError("Mat khau khong duoc dai qua 72 ky tu")
    hashed = bcrypt.hashpw(raw, bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Check mật khẩu"""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        password_hash.encode("utf-8"),
    )


def create_access_token(user_id: int) -> str:
    """
    Tạo JWT
    """
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": str(user_id),
        "exp": expire,
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    if isinstance(token, bytes):
        token = token.decode("utf-8")
    return token


def decode_access_token(token: str) -> int:
    """Đọc JWT, trả về user_id"""

    if token.lower().startswith("bearer "):
        token = token[7:].strip()

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        user_id = payload.get("sub")
        if user_id is None:
            raise UnauthorizedError("Token khong hop le")
        return int(user_id)
    except ExpiredSignatureError:
        raise UnauthorizedError("Token da het han")
    except InvalidTokenError:
        raise UnauthorizedError("Token khong hop le")
