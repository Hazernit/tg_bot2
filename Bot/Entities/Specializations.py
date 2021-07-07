from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

class Specialization(Base):
    __tablename__ = 'specializations'
    id = Column(Integer, primary_key=True)
    executor_id = Column(Integer, ForeignKey("executors.id"), nullable=False)
    specializationName = Column(String(45))

    executor = relationship("Executor", back_populates="specializations")
    