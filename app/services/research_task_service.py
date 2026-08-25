# Nghiệp vụ nhiệm vụ nghiên cứu. Router chỉ gọi các hàm ở đây.
from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.dependencies.project import get_membership
from app.models.research_task import ResearchTask
from app.models.user import User

# Trạng thái và độ ưu tiên được phép (workflow)
STATUS_HOP_LE = ("TODO", "IN_PROGRESS", "DONE")
PRIORITY_HOP_LE = ("LOW", "MEDIUM", "HIGH")
SORT_HOP_LE = ("created_at", "due_date")


def check_status(status: str):
    """status chỉ được là TODO / IN_PROGRESS / DONE."""
    if status not in STATUS_HOP_LE:
        raise BadRequestError("status phai la TODO, IN_PROGRESS hoac DONE")
    return status


def check_priority(priority: str):
    """priority chỉ được là LOW / MEDIUM / HIGH."""
    if priority not in PRIORITY_HOP_LE:
        raise BadRequestError("priority phai la LOW, MEDIUM hoac HIGH")
    return priority


def check_title(title: str):
    """Tiêu đề không được rỗng."""
    title = title.strip()
    if title == "":
        raise BadRequestError("Tieu de khong duoc de trong")
    return title


def check_assignee_la_thanh_vien(db: Session, project_id: int, assignee_id: int):
    """Người được giao việc phải là thành viên đề tài. Không thì 400."""
    member = get_membership(db, project_id, assignee_id)
    if member is None:
        raise BadRequestError("Chi duoc giao viec cho thanh vien cua de tai")


def get_task_or_404(db: Session, task_id: int) -> ResearchTask:
    """Tìm nhiệm vụ theo id. Không có thì 404."""
    task = db.query(ResearchTask).filter(ResearchTask.id == task_id).first()
    if task is None:
        raise NotFoundError("Khong tim thay nhiem vu")
    return task


def get_role_in_project(db: Session, project_id: int, user_id: int):
    """Trả về role OWNER/MEMBER, hoặc None nếu không phải thành viên."""
    member = get_membership(db, project_id, user_id)
    if member is None:
        return None
    return member.role


def require_task_member(db: Session, task: ResearchTask, current_user: User):
    """User phải là thành viên đề tài chứa nhiệm vụ này. Không thì 403."""
    role = get_role_in_project(db, task.project_id, current_user.id)
    if role is None:
        raise ForbiddenError("Ban khong phai thanh vien de tai cua nhiem vu nay")
    return role


def create_task(
    db: Session,
    project_id: int,
    title: str,
    description: Optional[str],
    due_date,
    priority: Optional[str],
    status: Optional[str],
    assignee_id: Optional[int],
):
    """Tạo nhiệm vụ trong 1 đề tài."""
    title = check_title(title)
    priority = check_priority(priority or "MEDIUM")
    status = check_status(status or "TODO")

    if assignee_id is not None:
        check_assignee_la_thanh_vien(db, project_id, assignee_id)

    task = ResearchTask(
        project_id=project_id,
        title=title,
        description=description,
        due_date=due_date,
        priority=priority,
        status=status,
        assignee_id=assignee_id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def list_tasks(
    db: Session,
    project_id: int,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assignee_id: Optional[int] = None,
    title: Optional[str] = None,
    skip: int = 0,
    limit: int = 10,
    sort_by: str = "created_at",
):
    """
    Lấy nhiệm vụ của ĐÚNG 1 đề tài.
    Có thể lọc status, priority, assignee_id, tìm theo title.
    Phân trang: skip (bỏ bao nhiêu dòng) + limit (lấy bao nhiêu dòng).
    Sắp xếp theo created_at hoặc due_date.
    """
    query = db.query(ResearchTask).filter(ResearchTask.project_id == project_id)

    if status:
        query = query.filter(ResearchTask.status == check_status(status))
    if priority:
        query = query.filter(ResearchTask.priority == check_priority(priority))
    if assignee_id is not None:
        query = query.filter(ResearchTask.assignee_id == assignee_id)
    if title:
        query = query.filter(ResearchTask.title.like(f"%{title}%"))

    if sort_by not in SORT_HOP_LE:
        raise BadRequestError("sort_by chi duoc la created_at hoac due_date")

    cot_sort = ResearchTask.created_at if sort_by == "created_at" else ResearchTask.due_date
    query = query.order_by(cot_sort.desc())

    total = query.count()
    items = query.offset(skip).limit(limit).all()
    return items, total


def update_task(
    db: Session,
    task: ResearchTask,
    current_user: User,
    title: Optional[str],
    description: Optional[str],
    due_date,
    priority: Optional[str],
    status: Optional[str],
    assignee_id: Optional[int],
):
    """
    PATCH: chỉ sửa field nào client gửi lên.
    OWNER: sửa được hết.
    Assignee (người được giao): chỉ sửa status.
    Member thường: 403.
    """
    role = require_task_member(db, task, current_user)
    la_owner = role == "OWNER"
    la_assignee = task.assignee_id == current_user.id

    if not la_owner and not la_assignee:
        raise ForbiddenError("Chi OWNER hoac nguoi duoc giao viec moi duoc sua")

    # Assignee không phải owner thì chỉ được đổi status
    if la_assignee and not la_owner:
        if title is not None or description is not None or due_date is not None:
            raise ForbiddenError("Nguoi duoc giao chi duoc doi status")
        if priority is not None or assignee_id is not None:
            raise ForbiddenError("Nguoi duoc giao chi duoc doi status")
        if status is not None:
            task.status = check_status(status)
        db.commit()
        db.refresh(task)
        return task

    # OWNER sửa các field được gửi lên
    if title is not None:
        task.title = check_title(title)
    if description is not None:
        task.description = description
    if due_date is not None:
        task.due_date = due_date
    if priority is not None:
        task.priority = check_priority(priority)
    if status is not None:
        task.status = check_status(status)
    if assignee_id is not None:
        check_assignee_la_thanh_vien(db, task.project_id, assignee_id)
        task.assignee_id = assignee_id

    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: ResearchTask, current_user: User):
    """Chỉ OWNER đề tài được xóa nhiệm vụ."""
    role = require_task_member(db, task, current_user)
    if role != "OWNER":
        raise ForbiddenError("Chi OWNER moi duoc xoa nhiem vu")
    db.delete(task)
    db.commit()
