# Nghiệp vụ đề tài nghiên cứu + thành viên
from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, NotFoundError
from app.models.research_project import ResearchMember, ResearchProject
from app.models.research_task import ResearchTask
from app.models.user import User

# Tên đề tài tối đa 255 ký tự 
MAX_NAME_LENGTH = 255


def check_project_name(name: str):
    """Tên không được rỗng và không dài quá 255 ký tự"""
    if name is None:
        raise BadRequestError("Ten de tai khong duoc de trong")
    name = name.strip()
    if name == "":
        raise BadRequestError("Ten de tai khong duoc de trong")
    if len(name) > MAX_NAME_LENGTH:
        raise BadRequestError("Ten de tai khong duoc qua 255 ky tu")
    return name


def create_project(db: Session, current_user: User, name: str, description: Optional[str]):
    """User đang login tạo đề tài và tự thành OWNER"""
    name = check_project_name(name)

    project = ResearchProject(
        name=name,
        description=description,
        owner_id=current_user.id,
    )
    db.add(project)
    db.flush()  # có project.id trước khi thêm member, chưa commit

    member = ResearchMember(
        project_id=project.id,
        user_id=current_user.id,
        role="OWNER",
    )
    db.add(member)
    db.commit()
    db.refresh(project)
    return project


def list_my_projects(db: Session, current_user: User, name: Optional[str] = None):
    """Lấy đề tài mà user là owner hoặc member. Có thể tìm theo tên."""
    query = (
        db.query(ResearchProject)
        .join(ResearchMember, ResearchMember.project_id == ResearchProject.id)
        .filter(ResearchMember.user_id == current_user.id)
    )
    if name:
        query = query.filter(ResearchProject.name.like(f"%{name}%"))
    return query.all()


def update_project(db: Session, project: ResearchProject, name: Optional[str], description: Optional[str]):
    """Sửa tên / mô tả. Chỉ field nào gửi lên mới đổi."""
    if name is not None:
        project.name = check_project_name(name)
    if description is not None:
        project.description = description
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project: ResearchProject):
    """Xóa đề tài. Xóa task và member trước vì có khóa ngoại."""
    db.query(ResearchTask).filter(ResearchTask.project_id == project.id).delete()
    db.query(ResearchMember).filter(ResearchMember.project_id == project.id).delete()
    db.delete(project)
    db.commit()


def add_member(db: Session, project: ResearchProject, user_id: int):
    """OWNER thêm user vào đề tài. Trùng thành viên thì báo lỗi."""
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise NotFoundError("Khong tim thay user")

    existed = (
        db.query(ResearchMember)
        .filter(
            ResearchMember.project_id == project.id,
            ResearchMember.user_id == user_id,
        )
        .first()
    )
    if existed:
        raise BadRequestError("User nay da la thanh vien de tai")

    member = ResearchMember(
        project_id=project.id,
        user_id=user_id,
        role="MEMBER",
    )
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def remove_member(db: Session, project: ResearchProject, user_id: int):
    """OWNER xóa thành viên. Không được xóa OWNER cuối cùng."""
    member = (
        db.query(ResearchMember)
        .filter(
            ResearchMember.project_id == project.id,
            ResearchMember.user_id == user_id,
        )
        .first()
    )
    if member is None:
        raise NotFoundError("Khong tim thay thanh vien trong de tai")

    if member.role == "OWNER":
        owner_count = (
            db.query(ResearchMember)
            .filter(
                ResearchMember.project_id == project.id,
                ResearchMember.role == "OWNER",
            )
            .count()
        )
        if owner_count <= 1:
            raise BadRequestError("Khong duoc xoa OWNER cuoi cung cua de tai")

    db.delete(member)
    db.commit()


def list_members(db: Session, project_id: int):
    """Danh sách thành viên và role trong đề tài."""
    return (
        db.query(ResearchMember)
        .filter(ResearchMember.project_id == project_id)
        .all()
    )
