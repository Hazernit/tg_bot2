from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

class ExecutorStatistic(Base):
    __tablename__ = 'executor_stats'
    id = Column(Integer, primary_key=True)
    rating = Column(Integer)
    numСompletedOrders = Column(Integer)

    executor = relationship("Executor", back_populates="stats")
    