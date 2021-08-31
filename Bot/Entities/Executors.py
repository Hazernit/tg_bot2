from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship

class Executor(Base):
    __tablename__ = 'executors'
    id = Column(Integer, primary_key=True)
    tgid = Column(Integer, nullable=False)
    stats_id = Column(Integer, ForeignKey("executor_stats.id"), nullable=False)
    wait_confirm = Column(Boolean, nullable=False)
    initial_confirm = Column(Boolean, nullable=False)

    user = relationship("User", uselist=False, back_populates="executor")
    orders = relationship("Order", back_populates="executor")
    stats = relationship("ExecutorStatistic", back_populates="executor", cascade="save-update, all, delete")
    specializations = relationship("Specialization", back_populates="executor", cascade="save-update, all, delete, delete-orphan")