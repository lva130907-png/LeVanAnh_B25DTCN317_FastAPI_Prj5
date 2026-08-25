# API Auth: đăng ký và đăng nhập. Không cần JWT.
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.exceptions import LOI_CHUNG
from app.db.database import get_db
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse
from app.services.auth_service import login_user, register_user

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Dang ky tai khoan",
    description="Tao user moi. Email trung -> 400. role luon la USER. Khong luu mat khau goc.",
    responses={201: {"description": "Tao thanh cong"}, 400: LOI_CHUNG[400]},
)
def register(data: UserCreate, db: Session = Depends(get_db)):
    """POST /auth/register"""
    return register_user(db, data)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Dang nhap, nhan JWT",
    description="Gui email + password. Dung thi tra access_token. Sai -> 401. Tai khoan khoa -> 403.",
    responses={200: {"description": "Co access_token"}, 401: LOI_CHUNG[401], 403: LOI_CHUNG[403]},
)
def login(data: UserLogin, db: Session = Depends(get_db)):
    """POST /auth/login"""
    token = login_user(db, data)
    return TokenResponse(access_token=token)
