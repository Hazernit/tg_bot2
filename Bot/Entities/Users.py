from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    tgid = Column(Integer, nullable=False)
    type = Column(String(16))
    customer_id = Column(Integer, ForeignKey('customers.id'))
    executor_id = Column(Integer, ForeignKey('executors.id'))
    wallet_id = Column(Integer, ForeignKey('wallets.id'))

    customer = relationship("Customer", back_populates="user")
    executor = relationship("Executor", back_populates="user")
    wallet = relationship("Wallet", back_populates="user")
    withdraws = relationship("Withdraw", back_populates="user")
    role = relationship("Role", uselist=False, back_populates="user")
    assessments = relationship("Assessment", back_populates="user")

    def get_role(self):
        return self.roles