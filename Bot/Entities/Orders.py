from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship

class Order(Base):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    executor_id = Column(Integer, ForeignKey("executors.id"))
    state = Column(String(45), nullable=False)
    title = Column(String(128), nullable=False)
    description = Column(Text, nullable=False)
    budget = Column(Integer)
    specialization = Column(String(45))
    billId = Column(String(38))

    customer = relationship("Customer", back_populates="orders")
    executor = relationship("Executor", back_populates="orders")
    assessments = relationship("Assessment", back_populates="order")
    attachments = relationship("Attachment", back_populates="order")
    