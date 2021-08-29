from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

class Assessment(Base):
    __tablename__ = 'assessments'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    account_type = Column(String(12))
    rating = Column(Integer, nullable=True)
    comment = Column(String(1024), nullable=True)

    order = relationship("Order", back_populates="assessments")
    user = relationship("User", back_populates="assessments")
    criteria = relationship("Criteria", back_populates="assessment")