from sqlalchemy import Column, Integer, String, Float
from database import Base


class Student(Base):

    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    age = Column(Integer)
    course = Column(String(100))
    city = Column(String(100))
    marks = Column(Float)

    # New columns
    email = Column(String(100), nullable=True)
    phone = Column(String(15), nullable=True)
    gender = Column(String(20), nullable=True)
    address = Column(String(200), nullable=True)
    college = Column(String(150), nullable=True)
    semester = Column(Integer, nullable=True)