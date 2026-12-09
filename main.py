from fastapi import FastAPI, Depends,HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional 
from database import engine, Base, get_db
import models
import pandas as pd
from fastapi import UploadFile, File, HTTPException
from pydantic import EmailStr, Field
from pwdlib import PasswordHash
from jose import jwt
from jose import JWTError, jwt
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field, field_validator

# Create database tables automatically
Base.metadata.create_all(bind=engine)
password_hash = PasswordHash.recommended()

# Create FastAPI application
app = FastAPI()

# JWT Configuration

SECRET_KEY = "my_super_secret_key_change_this_later"

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 30

from datetime import datetime, timedelta, timezone
from jose import jwt


def create_access_token(data: dict):

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt

def verify_access_token(token: str):

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        email = payload.get("sub")

        if email is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return email

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Token is invalid or expired"
        )

bearer_scheme = HTTPBearer()
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    email = verify_access_token(token)

    user = db.query(models.User).filter(
        models.User.email == email
    ).first()

    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user

    email = verify_access_token(token)

    user = db.query(models.User).filter(
        models.User.email == email
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user

# Home API
@app.get("/")
def home():
    return {"message": "Student Management API is running!"}


# Test database connection
@app.get("/test-db")
def test_database(db: Session = Depends(get_db)):
    return {"message": "Database connected successfully!"}
from pydantic import BaseModel

# Student input structure
from typing import Optional

class StudentCreate(BaseModel):
    name: str
    age: int
    course: str
    city: str
    marks: float

    email: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[str] = None
    address: Optional[str] = None
    college: Optional[str] = None
    semester: Optional[int] = None

class UserRegister(BaseModel):
    username: str
    email: EmailStr
    gender: str
    age: int
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if not any(c.isupper() for c in value):
            raise ValueError("Password must contain an uppercase letter")

        if not any(c.islower() for c in value):
            raise ValueError("Password must contain a lowercase letter")

        if not any(c.isdigit() for c in value):
            raise ValueError("Password must contain a number")

        if not any(c in "@#$%^&+=!" for c in value):
            raise ValueError("Password must contain a special character")

        return value

class UserLogin(BaseModel):
    username: str
    email: EmailStr
    password: str

# POST API - Add new student
@app.post("/students/")
def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    new_student = models.Student(
        name=student.name,
        age=student.age,
        course=student.course,
        city=student.city,
        marks=student.marks,
        email=student.email,
        phone=student.phone,
        gender=student.gender,
        address=student.address,
        college=student.college,
        semester=student.semester
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "message": "Student added successfully",
        "student_id": new_student.id
    }

    # Create new student object
    new_student = models.Student(
        name=student.name,
        age=student.age,
        course=student.course,
        city=student.city,
        marks=student.marks
    )

    # Insert student into database
    db.add(new_student)

    # Save changes
    db.commit()

    # Refresh to get generated student ID
    db.refresh(new_student)

    return {
        "message": "Student added successfully",
        "student_id": new_student.id,
        "name": new_student.name
    }
# GET API - Display all students
@app.get("/students/")
def get_students(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    # Fetch all student records
    students = db.query(models.Student).all()

    return students
# GET API - Search student by ID
@app.get("/students/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db)):

    # Search student in database
    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    # Check if student exists
    if student is None:
        return {"message": "Student not found"}

    return student
# PUT API - Update student details
@app.put("/students/{student_id}")
def update_student(
    student_id: int,
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    existing_student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    existing_student.name = student.name
    existing_student.age = student.age
    existing_student.course = student.course
    existing_student.city = student.city
    existing_student.marks = student.marks

    existing_student.email = student.email
    existing_student.phone = student.phone
    existing_student.gender = student.gender
    existing_student.address = student.address
    existing_student.college = student.college
    existing_student.semester = student.semester

    db.commit()

    return {"message": "Student updated successfully"}

    
    # Find student by ID
    existing_student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    # Check if student exists
    if existing_student is None:
        return {"message": "Student not found"}

    # Update student details
        existing_student.email = student.email
        existing_student.address = student.address
        existing_student.college = student.college
        existing_student.semester = student.semester
        existing_student.enrollment_no = student.enrollment_no

    # Save updated data
    db.commit()

    return {"message": "Student updated successfully"}
# DELETE API - Delete student
@app.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Find student by ID
    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    # Check if student exists
    if student is None:
        return {"message": "Student not found"}

    # Delete student
    db.delete(student)

    # Save changes
    db.commit()

    return {"message": "Student deleted successfully"}

@app.post("/upload-excel/")
async def upload_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    if not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(
            status_code=400,
            detail="Please upload an Excel file"
        )

    try:
        df = pd.read_excel(file.file)

        required_columns = {"name", "age", "course", "city", "marks"}
        missing_columns = required_columns - set(df.columns)
        if missing_columns:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {sorted(missing_columns)}"
            )

        clean_df = df.astype(object).where(pd.notnull(df), None)
        records = clean_df.to_dict(orient="records")

        students_to_add = []
        for row in records:
            phone_val = row.get("phone")
            if phone_val is not None:
                phone_val = str(int(phone_val)) if isinstance(phone_val, float) else str(phone_val)

            semester_val = row.get("semester")
            if semester_val is not None:
                semester_val = int(semester_val)

            students_to_add.append(
                models.Student(
                    name=str(row["name"]),
                    age=int(row["age"]),
                    course=str(row["course"]),
                    city=str(row["city"]),
                    marks=float(row["marks"]),
                    email=str(row["email"]) if row.get("email") is not None else None,
                    phone=phone_val,
                    gender=str(row["gender"]) if row.get("gender") is not None else None,
                    address=str(row["address"]) if row.get("address") is not None else None,
                    college=str(row["college"]) if row.get("college") is not None else None,
                    semester=semester_val,
                )
            )

        db.add_all(students_to_add)
        db.commit()

        return {
            "message": "Excel file uploaded and saved to database successfully",
            "total_students": len(students_to_add),
            "columns": df.columns.tolist(),
            "students": records
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/register/")
def register_user(user: UserRegister, db: Session = Depends(get_db)):

    # Check duplicate username
    existing_username = db.query(models.User).filter(
        models.User.username == user.username
    ).first()

    if existing_username:
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        )

    # Check duplicate email
    existing_email = db.query(models.User).filter(
        models.User.email == str(user.email).lower()
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    # Hash password
    hashed_password = password_hash.hash(user.password)

    # Create new user
    new_user = models.User(
        username=user.username,
        email=str(user.email).lower(),
        gender=user.gender,
        age=user.age,
        hashed_password=hashed_password
    )

    # Save user in database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "Registration successful",
        "user_id": new_user.id,
        "username": new_user.username,
        "email": new_user.email,
        "gender": new_user.gender,
        "age": new_user.age
    }
@app.post("/login/")
def login_user(user: UserLogin, db: Session = Depends(get_db)):

    # Find user using username and email
    existing_user = db.query(models.User).filter(
        models.User.username == user.username,
        models.User.email == str(user.email).lower()
    ).first()

    # Check whether user exists
    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or email"
        )

    # Verify password
    if not password_hash.verify(
        user.password,
        existing_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect password"
        )

    # Generate JWT token
    access_token = create_access_token(
        data={"sub": existing_user.email}
    )

    return {
        "message": "Login successful",
        "username": existing_user.username,
        "email": existing_user.email,
        "access_token": access_token,
        "token_type": "bearer"
    }
@app.get("/profile/")
def get_profile(
    current_user: models.User = Depends(get_current_user)
):

    return {
        "message": "Authentication successful",
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "gender": current_user.gender,
        "age": current_user.age
    }