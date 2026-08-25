# Lỗi dùng chung + gắn handler trả JSON cùng 1 kiểu.
# Thêm handler cho lỗi validate và lỗi DB để không ra 500 ở case nghiệp vụ thường.
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


class AppException(Exception):
    """Lỗi gốc: có message và mã HTTP."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code


class BadRequestError(AppException):
    """400: dữ liệu gửi lên sai (ví dụ email đã tồn tại)."""

    def __init__(self, message: str = "Yeu cau khong hop le"):
        super().__init__(message=message, status_code=400)


class UnauthorizedError(AppException):
    """401: chưa đăng nhập / token sai / đăng nhập thất bại."""

    def __init__(self, message: str = "Chua xac thuc"):
        super().__init__(message=message, status_code=401)


class ForbiddenError(AppException):
    """403: đã đăng nhập nhưng không đủ quyền / tài khoản bị khóa."""

    def __init__(self, message: str = "Khong co quyen truy cap"):
        super().__init__(message=message, status_code=403)


class NotFoundError(AppException):
    """404: không tìm thấy dữ liệu."""

    def __init__(self, message: str = "Khong tim thay du lieu"):
        super().__init__(message=message, status_code=404)


# Dùng lại trên Swagger (responses=...) để hiện mã lỗi
LOI_CHUNG = {
    400: {"description": "Du lieu sai / vi pham nghiep vu", "content": {"application/json": {"example": {"success": False, "message": "Yeu cau khong hop le"}}}},
    401: {"description": "Chua dang nhap hoac token sai", "content": {"application/json": {"example": {"success": False, "message": "Chua xac thuc"}}}},
    403: {"description": "Khong du quyen", "content": {"application/json": {"example": {"success": False, "message": "Khong co quyen truy cap"}}}},
    404: {"description": "Khong tim thay", "content": {"application/json": {"example": {"success": False, "message": "Khong tim thay du lieu"}}}},
}


def register_exception_handlers(app):
    """Gắn handler vào FastAPI. Gọi 1 lần trong main.py."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "message": exc.message},
        )

    # Lỗi Pydantic (thiếu field, sai kiểu) — trước đây FastAPI trả 422, dễ gây rối khi test
    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=400,
            content={"success": False, "message": "Du lieu khong hop le"},
        )

    # Lỗi MySQL: trùng unique, sai khóa ngoại — không để thành 500
    @app.exception_handler(IntegrityError)
    async def integrity_handler(request: Request, exc: IntegrityError):
        return JSONResponse(
            status_code=400,
            content={"success": False, "message": "Du lieu khong hop le (trung hoac sai khoa ngoai)"},
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_handler(request: Request, exc: SQLAlchemyError):
        return JSONResponse(
            status_code=400,
            content={"success": False, "message": "Loi co so du lieu. Kiem tra ket noi MySQL va ten bang."},
        )
