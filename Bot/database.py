from sqlalchemy import Column, Integer, String, create_engine, orm
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.exc import SQLAlchemyError
from configReader import *
from contextlib import contextmanager
import logging
import traceback

logger = logging.getLogger(__name__)

engine = create_engine(f'mysql+mysqlconnector://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}/{DATABASE_DB}', pool_recycle=3600, pool_pre_ping=True)
dbSession = sessionmaker(bind=engine)

Base = declarative_base()

@contextmanager
def create_new_session():
    session = scoped_session(dbSession)
    try:
        yield session
    except SQLAlchemyError as e:
        logger.critical(e, exc_info=True)
    except: 
        logger.critical("Unhandled error with session: %s", traceback.format_exc())
    finally:
        session.close()