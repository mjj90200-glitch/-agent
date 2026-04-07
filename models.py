"""
SQLAlchemy 模型定义
"""
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from database import Base


class Task(Base):
    """定时任务模型"""
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False, comment="任务内容/用户输入")
    role = Column(String(50), default="Makima", comment="角色名称 (Makima, Yor, Rem)")
    status = Column(String(20), default="pending", comment="任务状态：pending, running, completed, failed")
    target_time = Column(DateTime(timezone=True), nullable=False, comment="目标触发时间")
    ai_response = Column(Text, nullable=True, comment="AI 生成的回复内容")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")
