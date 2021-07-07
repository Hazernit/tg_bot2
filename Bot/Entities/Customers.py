from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

class Customer(Base):
    __tablename__ = 'customers'
    id = Column(Integer, primary_key=True)
    tgid = Column(Integer, nullable=False)
    stats_id = Column(Integer, ForeignKey("customer_stats.id"), nullable=False)
    
    user = relationship("User", uselist=False, back_populates="customer")
    orders = relationship("Order", back_populates="customer")
    stats = relationship("CustomerStatistic", back_populates="customer")