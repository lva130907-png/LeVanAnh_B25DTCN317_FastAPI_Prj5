# File này kiểm tra quyền trên 1 đề tài: có phải thành viên / OWNER không
from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.models.research_project import ResearchMember, ResearchProject
from app.models.user import User


def get_project_or_404(project_id: int, db: Session) -> ResearchProject:
    """Tìm đề tài theo id. Không có thì 404."""
    project = db.query(ResearchProject).filter(ResearchProject.id == project_id).first()
    if project is None:
        raise NotFoundError("Khong tim thay de tai")
    return project


def get_membership(db: Session, project_id: int, user_id: int):
    """Lấy dòng thành viên (project_id + user_id). Không có thì trả None."""
    return (
        db.query(ResearchMember)
        .filter(
            ResearchMember.project_id == project_id,
            ResearchMember.user_id == user_id,
        )
        .first()
    )


def require_project_member(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Chỉ thành viên của đề tài mới đi tiếp. Trả về (project, current_user)."""
    project = get_project_or_404(project_id, db)
    member = get_membership(db, project_id, current_user.id)
    if member is None:
        raise ForbiddenError("Ban khong phai thanh vien de tai nay")
    return project, current_user


def require_project_owner(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Chỉ OWNER của đề tài mới đi tiếp. Trả về (project, current_user)."""
    project = get_project_or_404(project_id, db)
    member = get_membership(db, project_id, current_user.id)
    if member is None or member.role != "OWNER":
        raise ForbiddenError("Chi OWNER moi duoc lam thao tac nay")
    return project, current_user
