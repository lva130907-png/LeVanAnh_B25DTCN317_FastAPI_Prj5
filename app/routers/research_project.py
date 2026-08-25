# API de tai nghien cuu + thanh vien
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.exceptions import LOI_CHUNG
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.dependencies.project import require_project_member, require_project_owner
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.research_project import ResearchMemberResponse, ResearchProjectResponse
from app.schemas.research_project_request import AddMemberIn, ProjectCreateIn, ProjectUpdateIn
from app.services import research_project_service as service

router = APIRouter(prefix="/research-projects", tags=["Research Projects"])


@router.post(
    "",
    response_model=ResearchProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tao de tai",
    description="User login tao de tai, tu thanh OWNER. Ten rong hoac qua 255 ky tu -> 400.",
    responses={201: {"description": "Tao thanh cong"}, **{k: LOI_CHUNG[k] for k in (400, 401)}},
)
def create_research_project(
    data: ProjectCreateIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """POST /research-projects"""
    return service.create_project(db, current_user, data.name, data.description)


@router.get(
    "",
    response_model=List[ResearchProjectResponse],
    summary="Danh sach de tai cua toi",
    description="Chi de tai minh la owner hoac member. Query name de tim theo ten.",
    responses={200: {"description": "Danh sach de tai"}, 401: LOI_CHUNG[401]},
)
def list_research_projects(
    name: Optional[str] = Query(None, description="Tim theo ten de tai"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """GET /research-projects"""
    return service.list_my_projects(db, current_user, name)


@router.get(
    "/{project_id}",
    response_model=ResearchProjectResponse,
    summary="Chi tiet de tai",
    description="Chi thanh vien de tai duoc xem. Nguoi ngoai -> 403. Khong co de tai -> 404.",
    responses={200: {"description": "Chi tiet"}, **{k: LOI_CHUNG[k] for k in (401, 403, 404)}},
)
def get_research_project(ctx=Depends(require_project_member)):
    """GET /research-projects/{project_id}"""
    project, _current_user = ctx
    return project


@router.patch(
    "/{project_id}",
    response_model=ResearchProjectResponse,
    summary="Cap nhat de tai (OWNER)",
    description="PATCH: chi sua field gui len. Khong phai OWNER -> 403.",
    responses={200: {"description": "Da cap nhat"}, **{k: LOI_CHUNG[k] for k in (400, 401, 403, 404)}},
)
def patch_research_project(
    data: ProjectUpdateIn,
    ctx=Depends(require_project_owner),
    db: Session = Depends(get_db),
):
    """PATCH /research-projects/{project_id}"""
    project, _current_user = ctx
    return service.update_project(db, project, data.name, data.description)


@router.delete(
    "/{project_id}",
    response_model=MessageResponse,
    summary="Xoa de tai (OWNER)",
    description="Chi OWNER. Xoa luon task va member cua de tai.",
    responses={200: {"description": "Da xoa"}, **{k: LOI_CHUNG[k] for k in (401, 403, 404)}},
)
def delete_research_project(
    ctx=Depends(require_project_owner),
    db: Session = Depends(get_db),
):
    """DELETE /research-projects/{project_id}"""
    project, _current_user = ctx
    service.delete_project(db, project)
    return MessageResponse(message="Da xoa de tai")


@router.post(
    "/{project_id}/members",
    response_model=ResearchMemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Them thanh vien (OWNER)",
    description="OWNER them user. Trung thanh vien -> 400. User khong ton tai -> 404.",
    responses={201: {"description": "Da them"}, **{k: LOI_CHUNG[k] for k in (400, 401, 403, 404)}},
)
def add_project_member(
    data: AddMemberIn,
    ctx=Depends(require_project_owner),
    db: Session = Depends(get_db),
):
    """POST /research-projects/{project_id}/members"""
    project, _current_user = ctx
    return service.add_member(db, project, data.user_id)


@router.get(
    "/{project_id}/members",
    response_model=List[ResearchMemberResponse],
    summary="Danh sach thanh vien",
    description="Thanh vien de tai duoc xem. Tra ve user_id va role (OWNER/MEMBER).",
    responses={200: {"description": "Danh sach member"}, **{k: LOI_CHUNG[k] for k in (401, 403, 404)}},
)
def list_project_members(
    project_id: int,
    ctx=Depends(require_project_member),
    db: Session = Depends(get_db),
):
    """GET /research-projects/{project_id}/members"""
    return service.list_members(db, project_id)


@router.delete(
    "/{project_id}/members/{user_id}",
    response_model=MessageResponse,
    summary="Xoa thanh vien (OWNER)",
    description="Khong duoc xoa OWNER cuoi cung -> 400.",
    responses={200: {"description": "Da xoa member"}, **{k: LOI_CHUNG[k] for k in (400, 401, 403, 404)}},
)
def delete_project_member(
    user_id: int,
    ctx=Depends(require_project_owner),
    db: Session = Depends(get_db),
):
    """DELETE /research-projects/{project_id}/members/{user_id}"""
    project, _current_user = ctx
    service.remove_member(db, project, user_id)
    return MessageResponse(message="Da xoa thanh vien")
