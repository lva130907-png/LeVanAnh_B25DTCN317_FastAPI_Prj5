from fastapi import FastAPI

from app.core.exceptions import register_exception_handlers
from app.db.database import Base, engine
from app.models.research_project import ResearchMember, ResearchProject  # noqa: F401
from app.models.research_task import ResearchTask  # noqa: F401
from app.models.user import User  # noqa: F401
from app.routers import auth, research_project, research_task, users

# tags hiện trên Swagger (nhóm API cho dễ đọc)
MO_TA_TAGS = [
    {"name": "Health", "description": "Kiem tra server con chay khong."},
    {"name": "Auth", "description": "Dang ky, dang nhap, lay JWT. Khong can token."},
    {"name": "Users", "description": "Ho so ca nhan va danh sach user (ADMIN). Can JWT."},
    {"name": "Research Projects", "description": "De tai nghien cuu va thanh vien. Can JWT."},
    {"name": "Research Tasks", "description": "Nhiem vu trong de tai. Can JWT."},
]

app = FastAPI(
    title="Research Group Management API",
    version="1.0.0",
    description=(
        "API quan ly nhom nghien cuu.\n\n"
        "**Cach dung Swagger:**\n"
        "1. Goi POST /auth/register roi POST /auth/login.\n"
        "2. Copy `access_token`.\n"
        "3. Bam nut **Authorize**, dan token (khong can chu Bearer), bam Authorize.\n"
        "4. Goi cac API khac.\n\n"
        "Loi chung: `{ \"success\": false, \"message\": \"...\" }` voi ma 400/401/403/404."
    ),
    openapi_tags=MO_TA_TAGS,
)

register_exception_handlers(app)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(research_project.router)
app.include_router(research_task.router)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health", tags=["Health"], summary="Kiem tra server")
def health_check():
    """Tra ve ok neu server dang chay. Khong can dang nhap."""
    return {"status": "ok"}
