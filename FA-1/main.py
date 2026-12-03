from fastapi import FastAPI, Depends,HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional 
from database import engine, Base, get_db
import models
import pandas as pd
from fastapi import UploadFile, File, HTTPException

# Create database tables automatically
Base.metadata.create_all(bind=engine)

# Create FastAPI application
app = FastAPI()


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


# POST API - Add new student
@app.post("/students")
def add_student(student: StudentCreate, db: Session = Depends(get_db)):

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
@app.get("/students")
def get_students(db: Session = Depends(get_db)):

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
    db: Session = Depends(get_db)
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
def delete_student(student_id: int, db: Session = Depends(get_db)):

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
