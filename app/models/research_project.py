# Bảng research_projects: đề tài nghiên cứu
# Bảng research_members: thành viên của đề tài (bảng trung gian User N-N Project)
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.db.database import Base


class ResearchProject(Base):
    __tablename__ = "research_projects"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(255), nullable=False)

    description = Column(Text, nullable=True)

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    created_at = Column(DateTime, default=datetime.now, nullable=False)

    owner = relationship("User", back_populates="owned_projects")
    members = relationship("ResearchMember", back_populates="project")
    tasks = relationship("ResearchTask", back_populates="project")


class ResearchMember(Base):
    __tablename__ = "research_members"

    # 2 cột này ghép lại thành khóa chính (1 user chỉ join 1 lần vào 1 đề tài)
    project_id = Column(Integer, ForeignKey("research_projects.id"), primary_key=True)
    
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)

    role = Column(String(20), nullable=False)

    joined_at = Column(DateTime, default=datetime.now, nullable=False)

    project = relationship("ResearchProject", back_populates="members")
    user = relationship("User", back_populates="memberships")
