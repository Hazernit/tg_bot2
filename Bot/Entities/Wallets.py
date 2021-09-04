from sqlalchemy.sql.sqltypes import DECIMAL, FLOAT
from Bot import Base
from sqlalchemy import Column, Integer
from sqlalchemy.orm import relationship

class Wallet(Base):
    __tablename__ = 'wallets'
    id = Column(Integer, primary_key=True)
    balance = Column(FLOAT(10, False))
    

    user = relationship("User", back_populates="wallet")