from sqlalchemy import Column, Integer, String, create_engine, orm
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from configReader import DATABASE

engine = create_engine(f'mysql+mysqlconnector://{DATABASE["USER"]}:{DATABASE["PASSWORD"]}@{DATABASE["HOST"]}/{DATABASE["NAMEDB"]}', pool_recycle=3600)
dbContext = sessionmaker(bind=engine)()

Base = declarative_base()