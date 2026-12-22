
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Student Management API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Request body model
class StudentCreate(BaseModel):
    name: str
    age: int = Field(gt=0)
    course: str
    email: str


# Response model
class StudentResponse(BaseModel):
    id: int
    name: str
    age: int
    course: str
    email: str


# Temporary database
students = {}
next_id = 1


# 1. CREATE student
@app.post("/students", response_model=StudentResponse, status_code=201)
def create_student(student: StudentCreate):

    global next_id

    # Check duplicate email
    for existing in students.values():
        if existing["email"] == student.email:
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

    new_student = {
        "id": next_id,
        **student.model_dump()
    }

    students[next_id] = new_student
    next_id += 1

    return new_student


# 2. READ all students
# Query parameters: search and course
@app.get("/students", response_model=list[StudentResponse])
def get_students(
    search: str | None = None,
    course: str | None = None
):

    result = list(students.values())

    if search:
        result = [
            s for s in result
            if search.lower() in s["name"].lower()
        ]

    if course:
        result = [
            s for s in result
            if course.lower() == s["course"].lower()
        ]

    return result


# 3. READ one student
# Path parameter: student_id
@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student(student_id: int):

    if student_id not in students:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return students[student_id]


# 4. UPDATE student
@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, student: StudentCreate):

    if student_id not in students:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Check duplicate email belonging to another student
    for existing_id, existing in students.items():
        if existing["email"] == student.email and existing_id != student_id:
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

    updated_student = {
        "id": student_id,
        **student.model_dump()
    }

    students[student_id] = updated_student

    return updated_student


# 5. DELETE student
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    if student_id not in students:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    del students[student_id]

    return {
        "message": "Student deleted successfully"
    }
