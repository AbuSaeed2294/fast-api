from fastapi import FastAPI, Depends, HTTPException, Query, Header, APIRouter
from typing import Annotated
from functools import lru_cache
from uuid import uuid4
from pydantic import BaseModel
import asyncio

app = FastAPI(title="FastAPI - Dependency Injection")


# ==========================================================
# SHARED DATA
# ==========================================================

students = {
    1: {"id": 1, "name": "Ali", "grade": 8},
    2: {"id": 2, "name": "Sara", "grade": 7},
    3: {"id": 3, "name": "Ahmed", "grade": 8},
    4: {"id": 4, "name": "John", "grade": 9},
    5: {"id": 5, "name": "Mary", "grade": 8},
}


# ==========================================================
# 01. BASIC DEPENDENCY INJECTION
# ==========================================================


def get_school():

    # Reusable dependency function.

    return "ABC School"


@app.get("/examples/basic")
def basic_dependency(school: str = Depends(get_school)):

    # FastAPI executes get_school() automatically.
    # The returned value is injected into school.

    return {"school": school}


# GET /examples/basic
#
# Output:
# {"school": "ABC School"}


# ==========================================================
# 02. MODERN ANNOTATED SYNTAX
# ==========================================================


@app.get("/examples/annotated")
def annotated_dependency(school: Annotated[str, Depends(get_school)]):

    # Recommended modern implementation.
    # Separates type annotation from dependency metadata.

    return {"school": school}


# GET /examples/annotated
#
# Output:
# {"school": "ABC School"}


# ==========================================================
# 03. REUSABLE DEPENDENCY TYPE ALIAS
# ==========================================================

SchoolDep = Annotated[str, Depends(get_school)]


@app.get("/examples/school-students")
def school_students(school: SchoolDep):

    return {"school": school, "students": list(students.values())}


@app.get("/examples/school-teachers")
def school_teachers(school: SchoolDep):

    return {"school": school, "teachers": ["Mr. John", "Ms. Sarah"]}


# Same dependency reused in multiple endpoints.
#
# GET /examples/school-students
# GET /examples/school-teachers


# ==========================================================
# 04. QUERY PARAMETERS INSIDE DEPENDENCIES
# ==========================================================


def pagination(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):

    # FastAPI extracts and validates query parameters.

    return {"skip": skip, "limit": limit}


PaginationDep = Annotated[dict, Depends(pagination)]


@app.get("/examples/pagination")
def get_paginated_students(params: PaginationDep):

    skip = params["skip"]
    limit = params["limit"]

    data = list(students.values())

    return {
        "total": len(data),
        "skip": skip,
        "limit": limit,
        "students": data[skip : skip + limit],
    }


# GET /examples/pagination?skip=1&limit=2
#
# Returns students Sara and Ahmed.
#
# GET /examples/pagination?limit=200
#
# HTTP 422 - Query validation error.


# ==========================================================
# 05. MULTIPLE QUERY PARAMETERS IN A DEPENDENCY
# ==========================================================


def student_filters(
    name: str | None = None, grade: Annotated[int | None, Query(ge=1, le=12)] = None
):

    return {"name": name, "grade": grade}


FiltersDep = Annotated[dict, Depends(student_filters)]


@app.get("/examples/filters")
def filter_students(filters: FiltersDep, params: PaginationDep):

    # An endpoint can receive multiple dependencies.

    result = list(students.values())

    if filters["name"] is not None:

        result = [
            student
            for student in result
            if filters["name"].lower() in student["name"].lower()
        ]

    if filters["grade"] is not None:

        result = [student for student in result if student["grade"] == filters["grade"]]

    skip = params["skip"]
    limit = params["limit"]

    return {"total": len(result), "students": result[skip : skip + limit]}


# GET /examples/filters?grade=8&skip=0&limit=2
#
# Total matching students: 3.
# Returned students: Ali and Ahmed.


# ==========================================================
# 06. PATH PARAMETERS INSIDE DEPENDENCIES
# ==========================================================


def get_student(student_id: int):

    # Centralized resource lookup.

    student = students.get(student_id)

    if student is None:

        raise HTTPException(status_code=404, detail="Student not found")

    return student


StudentDep = Annotated[dict, Depends(get_student)]


@app.get("/examples/student/{student_id}")
def student_details(student: StudentDep):

    return student


@app.get("/examples/student/{student_id}/grade")
def student_grade(student: StudentDep):

    return {"name": student["name"], "grade": student["grade"]}


# GET /examples/student/1
# {"id": 1, "name": "Ali", "grade": 8}
#
# GET /examples/student/1/grade
# {"name": "Ali", "grade": 8}
#
# GET /examples/student/99
# HTTP 404.
#
# Endpoint does not execute if the dependency fails.


# ==========================================================
# 07. HEADER AND AUTHENTICATION DEPENDENCY
# ==========================================================


def get_current_user(authorization: Annotated[str | None, Header()] = None):

    # Simulated authentication.
    # Hardcoded tokens are NOT production security.

    users = {
        "Bearer student-token": {"id": 1, "name": "Ali", "role": "student"},
        "Bearer admin-token": {"id": 2, "name": "Ahmed", "role": "admin"},
    }

    user = users.get(authorization)

    if user is None:

        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


CurrentUser = Annotated[dict, Depends(get_current_user)]


@app.get("/examples/profile")
def get_profile(user: CurrentUser):

    return user


# GET /examples/profile
#
# Header:
# Authorization: Bearer student-token
#
# HTTP 200
# {"id": 1, "name": "Ali", "role": "student"}
#
# Without valid token: HTTP 401.


# ==========================================================
# 08. SUB-DEPENDENCIES
# ==========================================================


def require_admin(user: CurrentUser):

    # This dependency depends on get_current_user.
    #
    # Execution order:
    # get_current_user -> require_admin -> endpoint.

    if user["role"] != "admin":

        raise HTTPException(status_code=403, detail="Administrator access required")

    return user


AdminUser = Annotated[dict, Depends(require_admin)]


@app.get("/examples/admin")
def admin_dashboard(admin: AdminUser):

    return {"message": f"Welcome {admin['name']}"}


# GET /examples/admin
#
# No token:
# HTTP 401.
#
# Authorization: Bearer student-token
# HTTP 403.
#
# Authorization: Bearer admin-token
# HTTP 200
# {"message": "Welcome Ahmed"}


# ==========================================================
# 09. CLASS-BASED DEPENDENCY
# ==========================================================


class Pagination:

    def __init__(
        self,
        skip: Annotated[int, Query(ge=0)] = 0,
        limit: Annotated[int, Query(ge=1, le=100)] = 10,
    ):

        self.skip = skip
        self.limit = limit


@app.get("/examples/class-dependency")
def class_dependency(params: Annotated[Pagination, Depends(Pagination)]):

    # FastAPI creates a Pagination object.

    return {"skip": params.skip, "limit": params.limit}


# GET /examples/class-dependency?skip=5&limit=20
#
# {"skip": 5, "limit": 20}


# ==========================================================
# 10. CLASS DEPENDENCY SHORTHAND
# ==========================================================


@app.get("/examples/class-shorthand")
def class_shorthand(params: Annotated[Pagination, Depends()]):

    # FastAPI infers the callable from the type.

    return {"skip": params.skip, "limit": params.limit}


# GET /examples/class-shorthand?skip=5&limit=20
#
# {"skip": 5, "limit": 20}


# ==========================================================
# 11. PARAMETERIZED CALLABLE DEPENDENCY
# ==========================================================


class RequireRole:

    def __init__(self, role: str):

        # Configure the required role.

        self.role = role

    def __call__(self, user: CurrentUser):

        # Executes when FastAPI resolves the dependency.

        if user["role"] != self.role:

            raise HTTPException(status_code=403, detail=f"{self.role} access required")

        return user


admin_checker = RequireRole("admin")
student_checker = RequireRole("student")


@app.get("/examples/role-admin")
def admin_role(user: Annotated[dict, Depends(admin_checker)]):

    return user


@app.get("/examples/role-student")
def student_role(user: Annotated[dict, Depends(student_checker)]):

    return user


# GET /examples/role-admin
# Authorization: Bearer admin-token
# HTTP 200.
#
# Authorization: Bearer student-token
# HTTP 403.


# ==========================================================
# 12. DEFAULT DEPENDENCY CACHING
# ==========================================================


def get_request_id():

    print("get_request_id executed")

    return str(uuid4())


@app.get("/examples/cache")
def cached_dependency(
    first: Annotated[str, Depends(get_request_id)],
    second: Annotated[str, Depends(get_request_id)],
):

    # Same dependency is resolved once by default
    # in this request.

    return {"first": first, "second": second, "same": first == second}


# GET /examples/cache
#
# first and second contain the same UUID.
# same = true.
#
# Console:
# get_request_id executed (once).


# ==========================================================
# 13. DISABLING DEPENDENCY CACHING
# ==========================================================


@app.get("/examples/no-cache")
def uncached_dependency(
    first: Annotated[str, Depends(get_request_id)],
    second: Annotated[str, Depends(get_request_id, use_cache=False)],
):

    # Second occurrence executes the dependency again.

    return {"first": first, "second": second, "same": first == second}


# GET /examples/no-cache
#
# first and second normally contain different UUIDs.
# same = false.
#
# Console:
# get_request_id executed (twice).


# ==========================================================
# 14. SHARED SUB-DEPENDENCY CACHING
# ==========================================================

RequestIdDep = Annotated[str, Depends(get_request_id)]


def get_service_a(request_id: RequestIdDep):

    return {"service": "A", "id": request_id}


def get_service_b(request_id: RequestIdDep):

    return {"service": "B", "id": request_id}


@app.get("/examples/shared-cache")
def shared_cache(
    a: Annotated[dict, Depends(get_service_a)],
    b: Annotated[dict, Depends(get_service_b)],
):

    # Both services share the same cached sub-dependency.

    return {"service_a": a, "service_b": b, "same": a["id"] == b["id"]}


# GET /examples/shared-cache
#
# get_request_id normally executes once.
# Both services receive the same ID.


# ==========================================================
# 15. DEPENDENCY WITH YIELD
# ==========================================================


def get_resource():

    print("Resource opened")

    resource = {"id": str(uuid4()), "status": "open"}

    try:

        # Provide resource to the endpoint.

        yield resource

    finally:

        # Cleanup during normal exit or exception unwinding.

        resource["status"] = "closed"

        print("Resource closed")


ResourceDep = Annotated[dict, Depends(get_resource)]


@app.get("/examples/yield")
def yield_dependency(resource: ResourceDep):

    print("Endpoint executed")

    return dict(resource)


# GET /examples/yield
#
# Response:
# {"id": "<generated UUID>", "status": "open"}
#
# Console:
# Resource opened
# Endpoint executed
# Resource closed


# ==========================================================
# 16. YIELD CLEANUP WHEN AN ERROR OCCURS
# ==========================================================


@app.get("/examples/yield-error")
def yield_error(resource: ResourceDep):

    # Intentionally fail after acquiring resource.

    raise HTTPException(status_code=400, detail="Processing failed")


# GET /examples/yield-error
#
# HTTP 400.
#
# Console still shows:
# Resource opened
# Resource closed


# ==========================================================
# 17. SIMULATED DATABASE SESSION DEPENDENCY
# ==========================================================


class FakeDatabase:

    def __init__(self):

        self.closed = False

        print("Database session created")

    def get_students(self):

        if self.closed:

            raise RuntimeError("Session is closed")

        return list(students.values())

    def close(self):

        self.closed = True

        print("Database session closed")


def get_db():

    db = FakeDatabase()

    try:

        yield db

    finally:

        db.close()


SessionDep = Annotated[FakeDatabase, Depends(get_db)]


@app.get("/examples/database")
def database_dependency(db: SessionDep):

    return db.get_students()


# GET /examples/database
#
# Returns all students.
#
# A new simulated database session is created
# and closed for each request.
#
# Later, replace FakeDatabase with SQLAlchemy Session.


# ==========================================================
# 18. ROUTE-LEVEL DEPENDENCY
# ==========================================================


@app.get("/examples/protected", dependencies=[Depends(require_admin)])
def protected_route():

    # Dependency executes before this endpoint.
    # Its returned value is not injected here.

    return {"message": "Protected resource"}


# GET /examples/protected
# Authorization: Bearer admin-token
# HTTP 200.
#
# Without valid credentials: HTTP 401 or 403.


# ==========================================================
# 19. MULTIPLE ROUTE-LEVEL DEPENDENCIES
# ==========================================================


def verify_client(x_client: Annotated[str | None, Header()] = None):

    if x_client != "school-app":

        raise HTTPException(status_code=403, detail="Invalid client")


@app.get(
    "/examples/multiple-checks",
    dependencies=[Depends(verify_client), Depends(require_admin)],
)
def multiple_checks():

    return {"message": "All checks passed"}


# GET /examples/multiple-checks
#
# Headers:
# X-Client: school-app
# Authorization: Bearer admin-token
#
# HTTP 200.
#
# X-Client is a demo check, not secure authentication.


# ==========================================================
# 20. ROUTER-LEVEL DEPENDENCY
# ==========================================================

admin_router = APIRouter(
    prefix="/admin", tags=["Admin"], dependencies=[Depends(require_admin)]
)


@admin_router.get("/students")
def admin_students():

    return list(students.values())


@admin_router.get("/teachers")
def admin_teachers():

    return ["Mr. John", "Ms. Sarah"]


app.include_router(admin_router)


# GET /admin/students
# GET /admin/teachers
#
# Both endpoints require:
# Authorization: Bearer admin-token


# ==========================================================
# 21. APPLICATION-LEVEL DEPENDENCY
# ==========================================================


def verify_application_request():

    print("Application dependency executed")


# Separate demonstration application.
# Avoid applying this dependency to unrelated examples.

global_app = FastAPI(dependencies=[Depends(verify_application_request)])


@global_app.get("/students")
def global_students():

    return list(students.values())


@global_app.get("/teachers")
def global_teachers():

    return ["Mr. John", "Ms. Sarah"]


app.mount("/global", global_app)


# GET /global/students
# GET /global/teachers
#
# Both execute verify_application_request.
#
# Mounted application documentation:
# /global/docs


# ==========================================================
# 22. ASYNCHRONOUS DEPENDENCY
# ==========================================================


async def fetch_school_details():

    # Simulate asynchronous network or database I/O.

    await asyncio.sleep(0.1)

    return {"name": "ABC School", "city": "Dubai"}


@app.get("/examples/async")
async def async_dependency(school: Annotated[dict, Depends(fetch_school_details)]):

    return school


# GET /examples/async
#
# {"name": "ABC School", "city": "Dubai"}
#
# FastAPI awaits asynchronous dependencies.


# ==========================================================
# 23. ASYNCHRONOUS YIELD DEPENDENCY
# ==========================================================


async def get_async_resource():

    print("Opening async resource")

    await asyncio.sleep(0.1)

    try:

        yield {"status": "connected"}

    finally:

        await asyncio.sleep(0.1)

        print("Closing async resource")


@app.get("/examples/async-yield")
async def async_yield_dependency(
    resource: Annotated[dict, Depends(get_async_resource)],
):

    return resource


# GET /examples/async-yield
#
# {"status": "connected"}
#
# Useful pattern for async database sessions
# and asynchronous resource cleanup.


# ==========================================================
# 24. APPLICATION-WIDE SETTINGS CACHE
# ==========================================================


class Settings(BaseModel):

    app_name: str = "School Management API"

    environment: str = "development"


@lru_cache
def get_settings():

    print("Creating settings object")

    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings)]


@app.get("/examples/settings")
def settings_dependency(settings: SettingsDep):

    return settings


# GET /examples/settings
#
# {
#     "app_name": "School Management API",
#     "environment": "development"
# }
#
# Settings object is normally reused across requests
# in the same process.
#
# Do not cache request-specific users or DB sessions.


# ==========================================================
# 25. DEPENDENCY INJECTION WITH SERVICE CLASSES
# ==========================================================


class StudentService:

    def __init__(self, db: SessionDep):

        # Database dependency injected into constructor.

        self.db = db

    def get_students(self):

        return self.db.get_students()


StudentServiceDep = Annotated[StudentService, Depends(StudentService)]


@app.get("/examples/service")
def service_dependency(service: StudentServiceDep):

    return service.get_students()


# GET /examples/service
#
# Execution:
# get_db()
#     -> StudentService(db)
#     -> service_dependency(service)
#     -> Database cleanup.
#
# Common architecture:
# Endpoint -> Service -> Repository -> Database.


# ==========================================================
# 26. DEPENDENCY OVERRIDES FOR TESTING
# ==========================================================


def fake_current_user():

    return {"id": 99, "name": "Test User", "role": "admin"}


def test_dependency_override():

    from fastapi.testclient import TestClient

    # Replace the original dependency during testing.

    app.dependency_overrides[get_current_user] = fake_current_user

    try:

        with TestClient(app) as client:

            response = client.get("/examples/profile")

            assert response.status_code == 200

            assert response.json()["name"] == "Test User"

            print("Dependency override test passed")

    finally:

        # Remove override after testing.

        app.dependency_overrides.pop(get_current_user, None)


# Run this test separately.
# Do not enable authentication overrides
# inside a running production application.
#
# python -c "import importlib; importlib.import_module('01_dependency_injection').test_dependency_override()"


# ==========================================================
# 27. PRACTICAL AI MODEL DEPENDENCY
# ==========================================================


class FakeAIModel:

    def predict(self, text: str):

        # Simulated prediction.

        return {"label": "positive", "confidence": 0.95}


@lru_cache
def get_ai_model():

    # Simulate loading a reusable model.

    print("Loading AI model")

    return FakeAIModel()


ModelDep = Annotated[FakeAIModel, Depends(get_ai_model)]


class PredictionRequest(BaseModel):

    text: str


@app.post("/examples/ai-prediction")
def predict(data: PredictionRequest, model: ModelDep, user: CurrentUser):

    # Multiple dependencies:
    # 1. Authenticated user.
    # 2. Reusable AI model.

    result = model.predict(data.text)

    return {"user": user["name"], "prediction": result}


# POST /examples/ai-prediction
#
# Header:
# Authorization: Bearer student-token
#
# Body:
# {"text": "I love learning FastAPI"}
#
# Output:
# {
#     "user": "Ali",
#     "prediction": {
#         "label": "positive",
#         "confidence": 0.95
#     }
# }
#
# This is a simulated model.
# Real models may require lifespan-based loading,
# concurrency controls and resource management.


# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. Dependency injection provides external dependencies
#    to a function or object.

# 2. Depends() is FastAPI's dependency injection mechanism.

# 3. Pass Depends(function), not Depends(function()).

# 4. Annotated is the recommended modern syntax.

# 5. Dependency return values are not automatically
#    validated against the injected parameter's type.

# 6. Dependencies can receive query parameters.

# 7. Dependencies can receive path parameters.

# 8. Dependencies can receive headers and request bodies.

# 9. A dependency can depend on another dependency.

# 10. FastAPI resolves the dependency graph automatically.

# 11. Dependencies can raise HTTPException.

# 12. If a dependency raises HTTPException,
#     the endpoint does not execute.

# 13. Classes can be used as dependencies.

# 14. Callable instances can implement __call__.

# 15. Parameterized dependencies support reusable
#     configurable behavior.

# 16. Dependency results are cached per request by default
#     when their cache keys match.

# 17. use_cache=False forces that dependency occurrence
#     to execute instead of reusing a cached result.

# 18. FastAPI dependency caching is not global caching.

# 19. yield dependencies support resource lifecycles.

# 20. Code before yield acquires resources.

# 21. finally handles cleanup during normal exit
#     or exception unwinding.

# 22. Parameter-level dependencies inject values.

# 23. Route-level dependencies perform shared checks.

# 24. Router-level dependencies apply to route groups.

# 25. Application-level dependencies apply to API
#     path operations.

# 26. Dependencies support def and async def.

# 27. Sync dependencies normally run in a thread pool.

# 28. Async dependencies run on the event loop.

# 29. Avoid blocking I/O inside async dependencies.

# 30. lru_cache provides process-local caching.

# 31. Never globally cache request-specific users
#     or database sessions.

# 32. app.dependency_overrides supports testing.

# 33. Remove test overrides after tests finish.

# 34. Dependencies improve separation of concerns.

# 35. Dependencies improve reusability and testability.

# 36. Dependency injection is different from middleware.

# 37. Authentication checks user identity.

# 38. Authorization checks user permissions.

# 39. Database session cleanup does not automatically
#     commit database transactions.

# 40. Dependency injection is useful for databases,
#     authentication, services, settings and AI models.
