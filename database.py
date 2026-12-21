from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base

engine = create_engine('sqlite:///monitor.db')
base = declarative_base()

class Site(base):
    __tablename__ = 'sites'
    id = Column(Integer, primary_key=True)
    url = Column(String, nullable=False, unique=True)




base.metadata.create_all(engine)

