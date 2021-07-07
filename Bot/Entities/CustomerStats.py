from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

class CustomerStatistic(Base):
    __tablename__ = 'customer_stats'
    id = Column(Integer, primary_key=True)
    rating = Column(Integer)
    numСompletedOrders = Column(Integer)

    customer = relationship("Customer", back_populates="stats")
    