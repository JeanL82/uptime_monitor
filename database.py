from sqlalchemy import DateTime, ForeignKey, create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base
from datetime import datetime

engine = create_engine('sqlite:///monitor.db')
base = declarative_base()

class Site(base):
    __tablename__ = "sites"
    id = Column(Integer, primary_key=True)
    url = Column(String, nullable=False, unique=True)


class Check(base):
    __tablename__ = "checks"
    id = Column(Integer, primary_key = True)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    status = Column(String, nullable=False)
    status_code = Column(Integer, nullable=True)
    response_time_ms = Column(Integer, nullable=True)
    checked_at = Column(DateTime, default=datetime.utcnow, nullable=False)


base.metadata.create_all(engine)

