from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]


class Course(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: float = Field(..., ge=0)


@app.post("/courses")
def create_course(data: Course):

    for c in courses:
        if c["code"].lower() == data.code.lower():
            raise HTTPException(
                status_code=409,
                detail="Course code already exists"
            )

    new_course = {
        "id": max(course["id"] for course in courses) + 1 if courses else 1,
        "code": data.code,
        "name": data.name,
        "duration": data.duration,
        "fee": data.fee
    }

    courses.append(new_course)

    return {
        "message": "Thêm khóa học thành công",
        "data": new_course
    }


@app.get("/courses")
def get_courses(
    keyword: str | None = Query(None),
    min_fee: float | None = Query(None),
    max_fee: float | None = Query(None)
):

    result = courses

    if keyword:
        keyword = keyword.lower()

        result = [
            c for c in result
            if keyword in c["name"].lower()
            or keyword in c["code"].lower()
        ]

    if min_fee is not None:
        result = [
            c for c in result
            if c["fee"] >= min_fee
        ]

    if max_fee is not None:
        result = [
            c for c in result
            if c["fee"] <= max_fee
        ]

    return {
        "message": "Lấy danh sách khóa học thành công",
        "data": result
    }


@app.get("/courses/{course_id}")
def get_course(course_id: int):

    for c in courses:
        if c["id"] == course_id:
            return {
                "message": "Lấy khóa học thành công",
                "data": c
            }

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )


@app.put("/courses/{course_id}")
def update_course(course_id: int, data: Course):

    course = None

    for c in courses:
        if c["id"] == course_id:
            course = c
            break

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    # Kiểm tra code bị trùng
    for c in courses:
        if c["code"].lower() == data.code.lower() and c["id"] != course_id:
            raise HTTPException(
                status_code=409,
                detail="Course code already exists"
            )

    course["code"] = data.code
    course["name"] = data.name
    course["duration"] = data.duration
    course["fee"] = data.fee

    return {
        "message": "Cập nhật khóa học thành công",
        "data": course
    }

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):

    for c in courses:
        if c["id"] == course_id:
            courses.remove(c)

            return {
                "message": "Xóa khóa học thành công",
                "data": c
            }

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )