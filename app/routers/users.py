# API User: ho so cua minh + danh sach user (chi ADMIN)
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.exceptions import LOI_CHUNG
from app.db.database import get_db
from app.dependencies.auth import get_current_user, require_admin
from app.models.user import User
from app.schemas.user import UserResponse
from app.services.user_service import search_users

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Xem ho so ca nhan",
    description="Can JWT. Khong tra password_hash. Token het han/sai -> 401.",
    responses={200: {"description": "Thong tin user hien tai"}, 401: LOI_CHUNG[401], 403: LOI_CHUNG[403]},
)
def get_me(current_user: User = Depends(get_current_user)):
    """GET /users/me"""
    return current_user


@router.get(
    "",
    response_model=List[UserResponse],
    summary="Danh sach / search user (ADMIN)",
    description="Chi ADMIN. Loc theo name, email, status (is_active).",
    responses={200: {"description": "Danh sach user"}, 401: LOI_CHUNG[401], 403: LOI_CHUNG[403]},
)
def get_users(
    name: Optional[str] = Query(None, description="Tim theo ten"),
    email: Optional[str] = Query(None, description="Tim theo email"),
    status: Optional[bool] = Query(None, description="True = dang hoat dong, False = bi khoa"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """GET /users"""
    return search_users(db, name=name, email=email, status=status)
