from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship

class Withdraw(Base):
    __tablename__ = 'withdraws'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    requisites = Column(String(500), nullable=False)
    sum = Column(Integer, nullable=False)
    closed = Column(Boolean, nullable=False)

    user = relationship("User", back_populates="withdraws")