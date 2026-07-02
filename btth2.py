from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class Student(BaseModel):
    code: str = Field(...)
    name: str = Field(...)
    email: str = Field(...)
    age: int = Field(..., gt=0)


@app.post("/students", status_code=status.HTTP_201_CREATED)
def add_student(student: Student):

    for item in students:
        if item["code"] == student.code:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Code is existed"
            )

    if student.name.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student name cannot be empty"
        )

    if student.email.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email cannot be empty"
        )

    new_student = {
        "id": len(students) + 1,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }

    students.append(new_student)

    return {
        "message": "Thêm học viên thành công",
        "data": new_student
    }


@app.get("/students")
def get_students():
    return students


@app.get("/students/{student_id}")
def get_student_detail(student_id: int):

    for student in students:
        if student["id"] == student_id:
            return student

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )


@app.put("/students/{student_id}", status_code=status.HTTP_200_OK)
def update_student(student_id: int, student: Student):

    student_found = None

    for item in students:
        if item["id"] == student_id:
            student_found = item
            break

    if student_found is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    for item in students:
        if item["code"] == student.code and item["id"] != student_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Code is existed"
            )

    if student.name.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student name cannot be empty"
        )

    if student.email.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email cannot be empty"
        )

    student_found.update(student.model_dump())

    return {
        "message": "Cập nhật thành công",
        "data": student_found
    }


@app.delete("/students/{student_id}", status_code=status.HTTP_200_OK)
def delete_student(student_id: int):

    student_found = None

    for student in students:
        if student["id"] == student_id:
            student_found = student
            break

    if student_found is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    students.remove(student_found)

    return {
        "message": "Xóa học viên thành công",
        "data": student_found
    }


@app.get("/students")
def get_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None),
    max_age: Optional[int] = Query(None)
):

    if (min_age is not None and min_age < 0) or (max_age is not None and max_age < 0):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="min_age and max_age must be greater than or equal to 0"
        )

    result = students

    if keyword:
        found = []

        for student in result:
            if (
                keyword.lower() in student["name"].lower()
                or keyword.lower() in student["code"].lower()
                or keyword.lower() in student["email"].lower()
            ):
                found.append(student)

        result = found

    if min_age is not None:
        filtered_min = []

        for student in result:
            if student["age"] >= min_age:
                filtered_min.append(student)

        result = filtered_min

    if max_age is not None:
        filtered_max = []

        for student in result:
            if student["age"] <= max_age:
                filtered_max.append(student)

        result = filtered_max

    return {
        "data": result
    }