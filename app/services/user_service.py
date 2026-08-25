# Xử lý nghiệp vụ liên quan tới danh sách user
from typing import Optional

from sqlalchemy.orm import Session

from app.models.user import User


def search_users(
    db: Session,
    name: Optional[str] = None,
    email: Optional[str] = None,
    status: Optional[bool] = None,
):
    """Lấy danh sách user"""
    query = db.query(User)

    if name:
        query = query.filter(User.full_name.like(f"%{name}%"))
    if email:
        query = query.filter(User.email.like(f"%{email}%"))
    if status is not None:
        query = query.filter(User.is_active == status)

    return query.all()
