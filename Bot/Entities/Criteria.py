from Bot import dbContext, Base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

class Criteria(Base):
    __tablename__ = 'criteria'
    id = Column(Integer, primary_key=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"))
    criteria_id = Column(Integer)

    assessment = relationship("Assessment", back_populates="criteria")