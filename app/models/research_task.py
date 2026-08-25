# Bảng research_tasks: nhiệm vụ trong 1 đề tài
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.db.database import Base


class ResearchTask(Base):
    __tablename__ = "research_tasks"

    id = Column(Integer, primary_key=True, index=True)

    project_id = Column(Integer, ForeignKey("research_projects.id"), nullable=False)

    title = Column(String(255), nullable=False)

    description = Column(Text, nullable=True)

    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Người được giao việc

    status = Column(String(20), nullable=False, default="TODO")

    priority = Column(String(20), nullable=False, default="MEDIUM") 

    due_date = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.now, nullable=False)

    project = relationship("ResearchProject", back_populates="tasks")
    assignee = relationship("User", back_populates="assigned_tasks")
