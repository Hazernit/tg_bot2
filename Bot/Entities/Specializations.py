from Bot import Base
from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship

class Specialization(Base):
    __tablename__ = 'specializations'
    id = Column(Integer, primary_key=True)
    executor_id = Column(Integer, ForeignKey("executors.id"), nullable=False)
    specializationId = Column(Integer)

    executor = relationship("Executor", back_populates="specializations")
    