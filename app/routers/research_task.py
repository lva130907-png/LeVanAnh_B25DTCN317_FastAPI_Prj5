# API nhiem vu nghien cuu (buoi 4)
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.exceptions import LOI_CHUNG
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.dependencies.project import require_project_member
from app.models.user import User
from app.schemas.common import MessageResponse, TaskListResponse
from app.schemas.research_task import ResearchTaskResponse
from app.schemas.research_task_request import TaskCreateIn, TaskUpdateIn
from app.services import research_task_service as service

router = APIRouter(tags=["Research Tasks"])


@router.post(
    "/research-projects/{project_id}/research-tasks",
    response_model=ResearchTaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tao nhiem vu",
    description=(
        "Thanh vien de tai duoc tao. assignee_id (neu co) phai la thanh vien de tai. "
        "status: TODO/IN_PROGRESS/DONE. priority: LOW/MEDIUM/HIGH."
    ),
    responses={201: {"description": "Tao thanh cong"}, **{k: LOI_CHUNG[k] for k in (400, 401, 403, 404)}},
)
def create_research_task(
    data: TaskCreateIn,
    ctx=Depends(require_project_member),
    db: Session = Depends(get_db),
):
    """POST /research-projects/{project_id}/research-tasks"""
    project, _current_user = ctx
    return service.create_task(
        db,
        project.id,
        data.title,
        data.description,
        data.due_date,
        data.priority,
        data.status,
        data.assignee_id,
    )


@router.get(
    "/research-projects/{project_id}/research-tasks",
    response_model=TaskListResponse,
    summary="List / filter / search nhiem vu",
    description=(
        "Chi task cua dung 1 de tai. Loc status, priority, assignee_id, tim title. "
        "Phan trang skip/limit. Sort created_at hoac due_date."
    ),
    responses={200: {"description": "Danh sach co total/skip/limit/items"}, **{k: LOI_CHUNG[k] for k in (400, 401, 403, 404)}},
)
def list_research_tasks(
    ctx=Depends(require_project_member),
    db: Session = Depends(get_db),
    status: Optional[str] = Query(None, description="TODO / IN_PROGRESS / DONE"),
    priority: Optional[str] = Query(None, description="LOW / MEDIUM / HIGH"),
    assignee_id: Optional[int] = Query(None, description="Loc theo nguoi duoc giao"),
    title: Optional[str] = Query(None, description="Tim theo tieu de"),
    skip: int = Query(0, ge=0, description="Offset: bo qua bao nhieu dong"),
    limit: int = Query(10, ge=1, le=100, description="So dong lay ve"),
    sort_by: str = Query("created_at", description="created_at hoac due_date"),
):
    """GET /research-projects/{project_id}/research-tasks"""
    project, _current_user = ctx
    items, total = service.list_tasks(
        db,
        project.id,
        status=status,
        priority=priority,
        assignee_id=assignee_id,
        title=title,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
    )
    return TaskListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=[ResearchTaskResponse.model_validate(x) for x in items],
    )


@router.get(
    "/research-tasks/{task_id}",
    response_model=ResearchTaskResponse,
    summary="Chi tiet nhiem vu",
    description="Phai la thanh vien de tai chua task. Khong phai member -> 403.",
    responses={200: {"description": "Chi tiet task"}, **{k: LOI_CHUNG[k] for k in (401, 403, 404)}},
)
def get_research_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """GET /research-tasks/{task_id}"""
    task = service.get_task_or_404(db, task_id)
    service.require_task_member(db, task, current_user)
    return task


@router.patch(
    "/research-tasks/{task_id}",
    response_model=ResearchTaskResponse,
    summary="Cap nhat nhiem vu",
    description="OWNER sua het field. Nguoi duoc giao chi doi status. Member thuong -> 403.",
    responses={200: {"description": "Da cap nhat"}, **{k: LOI_CHUNG[k] for k in (400, 401, 403, 404)}},
)
def patch_research_task(
    task_id: int,
    data: TaskUpdateIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """PATCH /research-tasks/{task_id}"""
    task = service.get_task_or_404(db, task_id)
    return service.update_task(
        db,
        task,
        current_user,
        data.title,
        data.description,
        data.due_date,
        data.priority,
        data.status,
        data.assignee_id,
    )


@router.delete(
    "/research-tasks/{task_id}",
    response_model=MessageResponse,
    summary="Xoa nhiem vu (OWNER)",
    description="Chi OWNER de tai duoc xoa.",
    responses={200: {"description": "Da xoa"}, **{k: LOI_CHUNG[k] for k in (401, 403, 404)}},
)
def delete_research_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """DELETE /research-tasks/{task_id}"""
    task = service.get_task_or_404(db, task_id)
    service.delete_task(db, task, current_user)
    return MessageResponse(message="Da xoa nhiem vu")
