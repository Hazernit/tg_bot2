from sqlalchemy import Column, Integer, String, create_engine, orm
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

engine = create_engine('mysql+mysqlconnector://bot:12345678Qwerty@localhost/studentSchoolTest')
dbContext = sessionmaker(bind=engine)()

Base = declarative_base()