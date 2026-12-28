from fastapi import FastAPI, APIRouter, Depends, HTTPException, Header, Query, status
from fastapi.responses import PlainTextResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Annotated

app = FastAPI(title="FastAPI - APIRouter")


# ==========================================================
# SHARED DATA
# ==========================================================

students = [
    {"id": 1, "name": "Ali", "grade": 8},
    {"id": 2, "name": "Sara", "grade": 7},
    {"id": 3, "name": "Ahmed", "grade": 8},
]


# ==========================================================
# 01. BASIC APIRouter
# ==========================================================

basic_router = APIRouter()


@basic_router.get("/examples/basic")
def basic_route():

    return {"message": "Basic router"}


# Register router with the main application.

app.include_router(basic_router)


# GET /examples/basic
# {"message": "Basic router"}


# ==========================================================
# 02. ROUTER PREFIX
# ==========================================================

students_router = APIRouter(prefix="/students")


@students_router.get("")
def get_students():

    return students


@students_router.get("/count")
def count_students():

    return {"total": len(students)}


app.include_router(students_router)


# GET /students
# GET /students/count
#
# Prefix avoids repeating /students.
# A nonempty prefix must not end with /.


# ==========================================================
# 03. PREFIX DURING INCLUDE_ROUTER
# ==========================================================

teachers_router = APIRouter()


@teachers_router.get("/list")
def get_teachers():

    return ["John", "David"]


app.include_router(teachers_router, prefix="/teachers")


# GET /teachers/list
#
# Prefix can also be provided when including a router.


# ==========================================================
# 04. COMBINING MULTIPLE PREFIXES
# ==========================================================

subjects_router = APIRouter(prefix="/subjects")


@subjects_router.get("")
def get_subjects():

    return ["Mathematics", "Science", "English"]


app.include_router(subjects_router, prefix="/api/v1")


# GET /api/v1/subjects
#
# Final path:
# Include prefix + Router prefix + Endpoint path.


# ==========================================================
# 05. ROUTER TAGS
# ==========================================================

attendance_router = APIRouter(prefix="/attendance", tags=["Attendance"])


@attendance_router.get("")
def get_attendance():

    return {"present": 25, "absent": 5}


@attendance_router.get("/summary")
def attendance_summary():

    return {"percentage": 83.33}


app.include_router(attendance_router)


# GET /attendance
# GET /attendance/summary
#
# Swagger groups both endpoints under Attendance.
# Tags do not change URL paths.


# ==========================================================
# 06. TAGS DURING INCLUDE_ROUTER
# ==========================================================

library_router = APIRouter(prefix="/library")


@library_router.get("/books")
def get_books():

    return ["Python", "Artificial Intelligence"]


app.include_router(library_router, tags=["Library"])


# GET /library/books
#
# Tags can be assigned while including a router.


# ==========================================================
# 07. ROUTER-LEVEL DEPENDENCIES
# ==========================================================


def require_admin(authorization: Annotated[str | None, Header()] = None):

    # Demonstration token only.

    if authorization != "Bearer admin-token":

        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


admin_router = APIRouter(
    prefix="/admin", tags=["Admin"], dependencies=[Depends(require_admin)]
)


@admin_router.get("/students")
def admin_students():

    return students


@admin_router.get("/teachers")
def admin_teachers():

    return ["John", "David"]


app.include_router(admin_router)


# GET /admin/students
# GET /admin/teachers
#
# Both require:
# Authorization: Bearer admin-token
#
# Missing or invalid token: HTTP 401.


# ==========================================================
# 08. DEPENDENCIES DURING INCLUDE_ROUTER
# ==========================================================

protected_router = APIRouter(prefix="/protected")


@protected_router.get("/reports")
def protected_reports():

    return {"report": "Confidential school report"}


app.include_router(protected_router, dependencies=[Depends(require_admin)])


# GET /protected/reports
#
# Requires:
# Authorization: Bearer admin-token


# ==========================================================
# 09. COMBINING ROUTER AND ENDPOINT DEPENDENCIES
# ==========================================================


def verify_client(x_client: Annotated[str | None, Header()] = None):

    if x_client != "school-app":

        raise HTTPException(status_code=403, detail="Invalid client")


management_router = APIRouter(
    prefix="/management", dependencies=[Depends(require_admin)]
)


@management_router.get("/reports", dependencies=[Depends(verify_client)])
def management_reports():

    return {"message": "All checks passed"}


app.include_router(management_router)


# GET /management/reports
#
# Required headers:
# Authorization: Bearer admin-token
# X-Client: school-app
#
# Both dependencies must succeed.


# ==========================================================
# 10. ROUTER-LEVEL RESPONSE DOCUMENTATION
# ==========================================================


class ErrorResponse(BaseModel):

    detail: str


exam_router = APIRouter(
    prefix="/exams",
    tags=["Exams"],
    responses={
        404: {"model": ErrorResponse, "description": "Exam not found"},
        500: {"description": "Internal server error"},
    },
)


@exam_router.get("/{exam_id}")
def get_exam(exam_id: int):

    if exam_id != 1:

        raise HTTPException(status_code=404, detail="Exam not found")

    return {"id": exam_id, "subject": "Mathematics"}


app.include_router(exam_router)


# GET /exams/1
# HTTP 200
#
# GET /exams/99
# HTTP 404
#
# responses={} documents possible responses.
# It does not automatically implement error handling.


# ==========================================================
# 11. DEFAULT RESPONSE CLASS
# ==========================================================

reports_router = APIRouter(prefix="/reports", default_response_class=PlainTextResponse)


@reports_router.get("/summary")
def report_summary():

    return "Total students: 3"


app.include_router(reports_router)


# GET /reports/summary
#
# Content-Type: text/plain
# Total students: 3


# ==========================================================
# 12. OVERRIDE DEFAULT RESPONSE CLASS
# ==========================================================

mixed_router = APIRouter(prefix="/mixed", default_response_class=PlainTextResponse)


@mixed_router.get("/text")
def text_report():

    return "School report"


@mixed_router.get("/json", response_class=JSONResponse)
def json_report():

    return {"report": "School report"}


app.include_router(mixed_router)


# GET /mixed/text -> Plain text
# GET /mixed/json -> JSON
#
# Individual endpoints can override router defaults.


# ==========================================================
# 13. HIDE ROUTER FROM SWAGGER
# ==========================================================

internal_router = APIRouter(prefix="/internal", include_in_schema=False)


@internal_router.get("/health")
def internal_health():

    return {"status": "healthy"}


app.include_router(internal_router)


# GET /internal/health
#
# Endpoint works but does not appear in Swagger.
# Hiding documentation is NOT security.


# ==========================================================
# 14. DEPRECATED ENDPOINTS
# ==========================================================

legacy_router = APIRouter(prefix="/legacy", tags=["Legacy"])


@legacy_router.get("/students", deprecated=True)
def legacy_students():

    return ["Ali", "Sara"]


app.include_router(legacy_router)


# GET /legacy/students
#
# Endpoint still works.
# Swagger marks it as deprecated.


# ==========================================================
# 15. NESTED ROUTERS
# ==========================================================

class_router = APIRouter(prefix="/classes")


@class_router.get("")
def get_classes():

    return ["Grade 7", "Grade 8"]


department_router = APIRouter(prefix="/departments")


@department_router.get("")
def get_departments():

    return ["Science", "Mathematics"]


school_router = APIRouter(prefix="/school")


# Include child routers first.

school_router.include_router(class_router)
school_router.include_router(department_router)


# Include the completed parent router.

app.include_router(school_router, prefix="/api/v1")


# GET /api/v1/school/classes
# GET /api/v1/school/departments
#
# Multiple router prefixes are combined.


# ==========================================================
# 16. API VERSIONING
# ==========================================================

v1_router = APIRouter(prefix="/api/v1", tags=["Version 1"])


@v1_router.get("/profile")
def profile_v1():

    return {"name": "Ali"}


v2_router = APIRouter(prefix="/api/v2", tags=["Version 2"])


@v2_router.get("/profile")
def profile_v2():

    return {"data": {"id": 1, "name": "Ali", "grade": 8}}


app.include_router(v1_router)
app.include_router(v2_router)


# GET /api/v1/profile
# {"name": "Ali"}
#
# GET /api/v2/profile
# {"data": {"id": 1, "name": "Ali", "grade": 8}}
#
# Both versions can coexist.


# ==========================================================
# 17. REUSE THE SAME ROUTER
# ==========================================================

shared_router = APIRouter()


@shared_router.get("/health")
def health():

    return {"status": "ok"}


app.include_router(shared_router, prefix="/public")

app.include_router(shared_router, prefix="/monitoring", include_in_schema=False)


# GET /public/health
# GET /monitoring/health
#
# Same router registered under different prefixes.


# ==========================================================
# 18. ROUTE ORDERING
# ==========================================================

search_router = APIRouter(prefix="/search-example")


# Register static routes before overlapping dynamic routes.


@search_router.get("/search")
def search_students(name: Annotated[str, Query(min_length=1)]):

    return [student for student in students if name.lower() in student["name"].lower()]


@search_router.get("/{student_id}")
def get_student(student_id: int):

    for student in students:

        if student["id"] == student_id:

            return student

    raise HTTPException(status_code=404, detail="Student not found")


app.include_router(search_router)


# GET /search-example/search?name=ali
# Returns matching students.
#
# GET /search-example/1
# Returns Ali.
#
# Incorrect registration order may cause
# the dynamic route to capture /search.


# ==========================================================
# 19. RESPONSE MODELS INSIDE ROUTERS
# ==========================================================


class StudentResponse(BaseModel):

    id: int
    name: str
    grade: int


response_router = APIRouter(prefix="/response-example")


@response_router.get("/students", response_model=list[StudentResponse])
def student_responses():

    return students


app.include_router(response_router)


# GET /response-example/students
#
# Response is validated and serialized
# using the Pydantic response model.


# ==========================================================
# 20. REQUEST BODY AND STATUS CODES
# ==========================================================


class StudentCreate(BaseModel):

    name: str = Field(min_length=2)

    grade: int = Field(ge=1, le=12)


creation_router = APIRouter(prefix="/creation-example")


@creation_router.post(
    "/students", status_code=status.HTTP_201_CREATED, response_model=StudentResponse
)
def create_student(data: StudentCreate):

    # Simulated creation.
    # No permanent storage in this example.

    return {"id": 100, **data.model_dump()}


app.include_router(creation_router)


# POST /creation-example/students
#
# Body:
# {"name": "Omar", "grade": 8}
#
# HTTP 201
# {"id": 100, "name": "Omar", "grade": 8}


# ==========================================================
# 21. ROUTER WITH SERVICE AND REPOSITORY
# ==========================================================


class StudentRepository:

    def get_all(self):

        # Data access responsibility.

        return students


class StudentService:

    def __init__(self, repository: StudentRepository):

        self.repository = repository

    def get_students_by_grade(self, grade: int):

        # Business logic responsibility.

        return [
            student
            for student in self.repository.get_all()
            if student["grade"] == grade
        ]


def get_repository():

    return StudentRepository()


RepositoryDep = Annotated[StudentRepository, Depends(get_repository)]


def get_service(repository: RepositoryDep):

    return StudentService(repository)


ServiceDep = Annotated[StudentService, Depends(get_service)]


service_router = APIRouter(prefix="/service-example", tags=["Layered Architecture"])


@service_router.get("/students", response_model=list[StudentResponse])
def service_students(grade: Annotated[int, Query(ge=1, le=12)], service: ServiceDep):

    # Router delegates business logic to service.

    return service.get_students_by_grade(grade)


app.include_router(service_router)


# GET /service-example/students?grade=8
#
# Returns Ali and Ahmed.
#
# Execution:
# Router -> Service -> Repository.


# ==========================================================
# 22. MOUNTING A SEPARATE APPLICATION
# ==========================================================

analytics_app = FastAPI(title="Independent Analytics API")


@analytics_app.get("/summary")
def analytics_summary():

    return {"total_students": len(students)}


app.mount("/analytics", analytics_app)


# GET /analytics/summary
#
# Separate Swagger:
# /analytics/docs
#
# Mounted apps can have their own OpenAPI schema.
# They are different from included routers.


# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. APIRouter groups related path operations.

# 2. APIRouter does not start a separate server.

# 3. include_router registers router operations
#    with the FastAPI application.

# 4. Prefix avoids repeating common URL segments.

# 5. Prefix can be configured in APIRouter
#    or include_router.

# 6. Multiple prefixes are concatenated.

# 7. A nonempty prefix must start with /.

# 8. A prefix must not end with /.

# 9. Tags organize Swagger documentation.

# 10. Tags do not change URL paths.

# 11. Router-level dependencies apply shared checks.

# 12. Dependency return values are not injected
#     when declared only in dependencies=[].

# 13. Router and endpoint dependencies can coexist.

# 14. responses={} documents possible HTTP responses.

# 15. default_response_class sets the default
#     response format for router operations.

# 16. Individual endpoints can override defaults.

# 17. include_in_schema=False hides documentation.

# 18. Hiding a route does not secure it.

# 19. deprecated=True marks an operation as deprecated.

# 20. Routers can include other routers.

# 21. Include child routers before their parent.

# 22. API versioning helps maintain compatibility.

# 23. The same router can be included multiple times.

# 24. Static routes should precede overlapping
#     dynamic routes.

# 25. Avoid duplicate HTTP method and path combinations.

# 26. APIRouter shares the parent application's
#     OpenAPI documentation.

# 27. Mounted applications can have independent docs.

# 28. Router handles HTTP communication.

# 29. Service handles business logic.

# 30. Repository handles data access.

# 31. Pydantic schemas define API data contracts.

# 32. Database models represent persistence structures.

# 33. Dependency injection connects application layers.

# 34. Separation of concerns improves maintainability.

# 35. Not every small project needs every layer.
