from sqlalchemy import Column, Integer, String, Float
from database import Base
from sqlalchemy import Column, Integer, String, Float, ForeignKey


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
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    username = Column(String(50), unique=True, nullable=False)

    email = Column(String(100), unique=True, nullable=False)

    gender = Column(String(20), nullable=False)

    age = Column(Integer, nullable=False)

    hashed_password = Column(String(255), nullable=False)