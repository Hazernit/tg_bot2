from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from constants import ADMIN_ROLES

class Role(Base):
    __tablename__ = 'roles'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    nameRole = Column(String(24), nullable=False)
    rank = Column(Integer)

    user = relationship("User", back_populates="role")

    def __init__(self, user):
        self.user = user

    def init_main_admin(self):
        self.nameRole = "Главный администратор"
        self.rank = ADMIN_ROLES["Главный администратор"]

    def init_admin(self):
        self.nameRole = "Администратор"
        self.rank = ADMIN_ROLES["Администратор"]
        
    def init_moderator(self):
        self.nameRole = "Модератор"
        self.rank = ADMIN_ROLES["Модератор"]

