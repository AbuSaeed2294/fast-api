
from fastapi import (
    FastAPI,
    HTTPException,
    Response,
    Header,
    status
)
from fastapi.responses import (
    JSONResponse,
    RedirectResponse
)
from pydantic import BaseModel, Field, EmailStr
from typing import Annotated

app = FastAPI(title="FastAPI - HTTP Status Codes")


# ==========================================================
# SHARED DATA AND MODELS
# ==========================================================

students = {
    1: {"id": 1, "name": "Ali", "grade": 8},
    2: {"id": 2, "name": "Sara", "grade": 7}
}

next_id = 3


class StudentCreate(BaseModel):

    name: str = Field(min_length=2)
    grade: int = Field(ge=1, le=12)


class StudentResponse(StudentCreate):

    id: int


class ErrorResponse(BaseModel):

    detail: str


# ==========================================================
# 01. HTTP 200 - OK
# ==========================================================

@app.get(
    "/examples/ok",
    status_code=status.HTTP_200_OK
)
def success_response():

    # Successful operation.
    # 200 is the default for ordinary FastAPI responses.

    return {"message": "Operation successful"}


# GET /examples/ok
#
# HTTP 200
# {"message": "Operation successful"}


# ==========================================================
# 02. HTTP 201 - CREATED
# ==========================================================

@app.post(
    "/examples/created",
    status_code=status.HTTP_201_CREATED,
    response_model=StudentResponse
)
def create_student(
    student: StudentCreate,
    response: Response
):

    global next_id

    # Create a new resource.

    new_student = {
        "id": next_id,
        **student.model_dump()
    }

    students[next_id] = new_student

    # Location identifies the newly created resource.

    response.headers["Location"] = (
        f"/students/{next_id}"
    )

    next_id += 1

    return new_student


# POST /examples/created
#
# Request:
# {"name": "Ahmed", "grade": 8}
#
# HTTP 201
# {"id": 3, "name": "Ahmed", "grade": 8}
#
# Header:
# Location: /students/3
#
# ID depends on previous operations.


# ==========================================================
# 03. HTTP 202 - ACCEPTED
# ==========================================================

@app.post(
    "/examples/accepted",
    status_code=status.HTTP_202_ACCEPTED
)
def accept_job():

    # Request accepted but processing is not completed.
    # Simulated job acceptance only.
    # No actual background task is started.

    return {
        "job_id": "job-101",
        "status": "pending"
    }


# POST /examples/accepted
#
# HTTP 202
# {"job_id": "job-101", "status": "pending"}


# ==========================================================
# 04. HTTP 204 - NO CONTENT
# ==========================================================

@app.delete(
    "/examples/no-content/{student_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_student(student_id: int):

    if student_id not in students:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    del students[student_id]

    # 204 must not contain a response body.

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


# DELETE /examples/no-content/1
#
# HTTP 204
# Response body: Empty
#
# Delete the same student again:
# HTTP 404 - Student not found.


# ==========================================================
# 05. DYNAMIC STATUS CODE - 200 OR 201
# ==========================================================

@app.put(
    "/examples/upsert/{student_id}",
    response_model=StudentResponse,
    responses={
        201: {"model": StudentResponse}
    }
)
def upsert_student(
    student_id: int,
    student: StudentCreate,
    response: Response
):

    global next_id

    # Check whether the resource already exists.

    exists = student_id in students

    students[student_id] = {
        "id": student_id,
        **student.model_dump()
    }

    if not exists:

        response.status_code = (
            status.HTTP_201_CREATED
        )

        response.headers["Location"] = (
            f"/students/{student_id}"
        )

        # Avoid reusing an explicitly assigned ID.

        next_id = max(next_id, student_id + 1)

    else:

        response.status_code = status.HTTP_200_OK

    # Response model validation still applies.

    return students[student_id]


# PUT /examples/upsert/10
#
# Request:
# {"name": "John", "grade": 9}
#
# First request: HTTP 201 Created.
# Repeated request: HTTP 200 OK.
#
# Output:
# {"id": 10, "name": "John", "grade": 9}


# ==========================================================
# 06. HTTP 301 - MOVED PERMANENTLY
# ==========================================================

@app.get("/examples/redirect-301")
def redirect_permanent():

    # Resource has permanently moved.
    # POST may be converted into GET by clients.

    return RedirectResponse(
        url="/examples/ok",
        status_code=status.HTTP_301_MOVED_PERMANENTLY
    )


# GET /examples/redirect-301
#
# HTTP 301
# Location: /examples/ok


# ==========================================================
# 07. HTTP 302 - FOUND
# ==========================================================

@app.get("/examples/redirect-302")
def redirect_temporary():

    # Resource temporarily available at another URL.
    # POST may be converted into GET.

    return RedirectResponse(
        url="/examples/ok",
        status_code=status.HTTP_302_FOUND
    )


# GET /examples/redirect-302
#
# HTTP 302
# Location: /examples/ok


# ==========================================================
# 08. HTTP 303 - SEE OTHER
# ==========================================================

@app.post("/examples/redirect-303")
def redirect_after_post():

    # Common Post/Redirect/Get pattern.
    # Redirect client to retrieve another resource.

    return RedirectResponse(
        url="/examples/ok",
        status_code=status.HTTP_303_SEE_OTHER
    )


# POST /examples/redirect-303
#
# HTTP 303
# Client normally follows with GET /examples/ok.


# ==========================================================
# 09. HTTP 307 - TEMPORARY REDIRECT
# ==========================================================

@app.post("/examples/redirect-307")
def redirect_preserve_method():

    # Temporary redirect.
    # Preserves the original HTTP method and body.
    # Default status of RedirectResponse is 307.

    return RedirectResponse(
        url="/examples/redirect-target",
        status_code=status.HTTP_307_TEMPORARY_REDIRECT
    )


@app.post("/examples/redirect-target")
def redirect_target(student: StudentCreate):

    return student


# POST /examples/redirect-307
#
# Request:
# {"name": "Ali", "grade": 8}
#
# HTTP 307
#
# Client follows with POST /examples/redirect-target
# using the original request body.


# ==========================================================
# 10. HTTP 308 - PERMANENT REDIRECT
# ==========================================================

@app.post("/examples/redirect-308")
def redirect_permanent_preserve_method():

    # Permanent redirect.
    # Preserves the original HTTP method and body.

    return RedirectResponse(
        url="/examples/redirect-target",
        status_code=status.HTTP_308_PERMANENT_REDIRECT
    )


# POST /examples/redirect-308
#
# Request:
# {"name": "Ali", "grade": 8}
#
# HTTP 308
# Location: /examples/redirect-target


# ==========================================================
# 11. HTTP 304 - NOT MODIFIED
# ==========================================================

@app.get("/examples/cache")
def cached_response(
    response: Response,
    if_none_match: Annotated[
        str | None, Header()
    ] = None
):

    # Simplified ETag example.
    # ETag identifies a representation version.

    etag = '"school-v1"'

    if if_none_match == etag:

        # Client already has the current representation.

        return Response(
            status_code=status.HTTP_304_NOT_MODIFIED,
            headers={"ETag": etag}
        )

    response.headers["ETag"] = etag

    return {"school": "ABC School"}


# GET /examples/cache
#
# HTTP 200
# ETag: "school-v1"
# {"school": "ABC School"}
#
# GET /examples/cache
# Header: If-None-Match: "school-v1"
#
# HTTP 304
# No response body.
#
# Production ETag matching must also handle
# multiple tags, weak tags and wildcard matching.


# ==========================================================
# 12. HTTP 400 - BAD REQUEST
# ==========================================================

@app.post("/examples/bad-request")
def register_subjects(subjects: list[str]):

    # Reject duplicate subjects.

    if len(subjects) != len(set(subjects)):

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate subjects are not allowed"
        )

    return {"subjects": subjects}


# POST /examples/bad-request
#
# Request:
# ["Math", "Math"]
#
# HTTP 400
# {"detail": "Duplicate subjects are not allowed"}


# ==========================================================
# 13. HTTP 401 - UNAUTHORIZED
# ==========================================================

@app.get("/examples/unauthorized")
def protected_profile(
    authorization: Annotated[
        str | None, Header()
    ] = None
):

    # Missing or invalid authentication credentials.
    # Demo token only - not production authentication.

    if authorization != "Bearer demo-token":

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return {"name": "Ali"}


# GET /examples/unauthorized
#
# Without a valid Authorization header:
# HTTP 401
#
# With header:
# Authorization: Bearer demo-token
#
# HTTP 200
# {"name": "Ali"}


# ==========================================================
# 14. HTTP 403 - FORBIDDEN
# ==========================================================

@app.get("/examples/forbidden")
def admin_dashboard(
    authorization: Annotated[
        str | None, Header()
    ] = None
):

    # Simulate authentication and role lookup.

    tokens = {
        "Bearer student-token": "student",
        "Bearer admin-token": "admin"
    }

    role = tokens.get(authorization)

    if role is None:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Authenticated but lacks permission.

    if role != "admin":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required"
        )

    return {"message": "Welcome administrator"}


# GET /examples/forbidden
#
# No token: HTTP 401.
#
# Authorization: Bearer student-token
# HTTP 403.
#
# Authorization: Bearer admin-token
# HTTP 200.
#
# Hardcoded tokens are for demonstration only.


# ==========================================================
# 15. HTTP 404 - NOT FOUND
# ==========================================================

@app.get(
    "/students/{student_id}",
    response_model=StudentResponse
)
def get_student(student_id: int):

    # Requested resource does not exist.

    student = students.get(student_id)

    if student is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    return student


# GET /students/1
# HTTP 200 if student exists.
#
# GET /students/999
# HTTP 404 if student does not exist.
#
# GET /students/abc
# HTTP 422 - Invalid path parameter.


# ==========================================================
# 16. HTTP 405 - METHOD NOT ALLOWED
# ==========================================================

@app.get("/examples/method")
def allowed_method():

    return {"message": "GET is supported"}


# GET /examples/method
# HTTP 200.
#
# POST /examples/method
# HTTP 405 - Method Not Allowed.
#
# FastAPI handles this automatically.
# Response includes the Allow header.


# ==========================================================
# 17. HTTP 409 - CONFLICT
# ==========================================================

registered_emails = {"ali@example.com"}


class Registration(BaseModel):

    email: EmailStr


@app.post(
    "/examples/conflict",
    status_code=status.HTTP_201_CREATED
)
def register_user(data: Registration):

    # Conflict with existing resource state.

    email = data.email.lower()

    if email in registered_emails:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    registered_emails.add(email)

    return {"email": email}


# POST /examples/conflict
#
# Request:
# {"email": "ali@example.com"}
#
# HTTP 409
# {"detail": "Email already registered"}
#
# New email: HTTP 201.
#
# Production applications also require database
# uniqueness constraints.


# ==========================================================
# 18. HTTP 422 - REQUEST VALIDATION ERROR
# ==========================================================

@app.post("/examples/validation")
def validate_student(student: StudentCreate):

    # FastAPI validates the request before this
    # endpoint function executes.

    return student


# POST /examples/validation
#
# Valid request:
# {"name": "Ali", "grade": 8}
# HTTP 200.
#
# Invalid request:
# {"name": "Ali", "grade": 20}
# HTTP 422.
#
# Missing required fields also produce HTTP 422.
#
# Older terminology: Unprocessable Entity.
# Current terminology: Unprocessable Content.


# ==========================================================
# 19. HTTP 429 - TOO MANY REQUESTS
# ==========================================================

@app.get("/examples/rate-limit")
def rate_limit():

    # Simulate an exceeded request allowance.
    # This does not implement actual rate limiting.

    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail="Rate limit exceeded",
        headers={"Retry-After": "60"}
    )


# GET /examples/rate-limit
#
# HTTP 429
# {"detail": "Rate limit exceeded"}
#
# Retry-After: 60
#
# Client should wait 60 seconds before retrying.


# ==========================================================
# 20. HTTP 500 - INTERNAL SERVER ERROR
# ==========================================================

@app.get("/examples/server-error")
def internal_server_error():

    # Intentional unhandled Python exception.

    result = 10 / 0

    return {"result": result}


# GET /examples/server-error
#
# HTTP 500 - Internal Server Error.
#
# Do not expose stack traces or internal secrets
# to clients in production.


# ==========================================================
# 21. HTTP 500 - RESPONSE VALIDATION ERROR
# ==========================================================

@app.get(
    "/examples/response-error",
    response_model=StudentResponse
)
def invalid_response():

    # The server returns invalid outgoing data.

    return {
        "id": "invalid",
        "name": "Ali",
        "grade": 8
    }


# GET /examples/response-error
#
# HTTP 500.
#
# Request validation failure  -> 422.
# Response validation failure -> 500.


# ==========================================================
# 22. HTTP 502 - BAD GATEWAY
# ==========================================================

@app.get("/examples/bad-gateway")
def bad_gateway():

    # Simulate an invalid upstream service response.

    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="Invalid upstream response"
    )


# GET /examples/bad-gateway
#
# HTTP 502
# {"detail": "Invalid upstream response"}


# ==========================================================
# 23. HTTP 503 - SERVICE UNAVAILABLE
# ==========================================================

@app.get("/examples/unavailable")
def service_unavailable():

    # Simulate temporary overload or maintenance.

    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Service temporarily unavailable",
        headers={"Retry-After": "120"}
    )


# GET /examples/unavailable
#
# HTTP 503
# Retry-After: 120
#
# {"detail": "Service temporarily unavailable"}


# ==========================================================
# 24. HTTP 504 - GATEWAY TIMEOUT
# ==========================================================

@app.get("/examples/gateway-timeout")
def gateway_timeout():

    # Simulate an upstream service timeout.

    raise HTTPException(
        status_code=status.HTTP_504_GATEWAY_TIMEOUT,
        detail="Upstream service timed out"
    )


# GET /examples/gateway-timeout
#
# HTTP 504
# {"detail": "Upstream service timed out"}


# ==========================================================
# 25. SETTING STATUS CODE USING JSONRESPONSE
# ==========================================================

@app.get("/examples/custom-response")
def custom_response():

    # Manually control status, headers and JSON body.
    # Returning Response directly bypasses automatic
    # response model validation and filtering.

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "code": "INVALID_REQUEST",
            "message": "The request is invalid"
        }
    )


# GET /examples/custom-response
#
# HTTP 400
# {
#     "code": "INVALID_REQUEST",
#     "message": "The request is invalid"
# }


# ==========================================================
# 26. DOCUMENTING ADDITIONAL STATUS CODES
# ==========================================================

@app.get(
    "/examples/documentation/{student_id}",
    response_model=StudentResponse,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Student not found"
        },
        503: {
            "model": ErrorResponse,
            "description": "Service unavailable"
        }
    }
)
def documented_response(student_id: int):

    # responses={} adds OpenAPI documentation.
    # It does not automatically generate or validate
    # these additional error responses.

    student = students.get(student_id)

    if student is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    return student


# Open /docs to view documented status codes.
#
# GET /examples/documentation/999
# HTTP 404.


# ==========================================================
# 27. WRONG VS CORRECT HTTP STATUS
# ==========================================================

@app.get("/examples/wrong-status")
def wrong_status():

    # WRONG:
    # A JSON status_code field does not change
    # the actual HTTP status code.

    return {
        "status_code": 404,
        "message": "Student not found"
    }


@app.get("/examples/correct-status")
def correct_status():

    # CORRECT:
    # Raise HTTPException with the actual status code.

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )


# GET /examples/wrong-status
# Actual HTTP status: 200.
#
# GET /examples/correct-status
# Actual HTTP status: 404.


# ==========================================================
# 28. EMPTY COLLECTION VS MISSING RESOURCE
# ==========================================================

@app.get(
    "/examples/search",
    response_model=list[StudentResponse]
)
def search_students(name: str):

    # No search results is not necessarily an error.
    # Return an empty list with HTTP 200.

    return [
        student
        for student in students.values()
        if name.lower() in student["name"].lower()
    ]


# GET /examples/search?name=unknown
#
# HTTP 200
# []
#
# Missing individual resource normally returns 404.


# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. 1xx - Informational responses.
# 2. 2xx - Successful operations.
# 3. 3xx - Redirection and related responses.
# 4. 4xx - Client errors.
# 5. 5xx - Server errors.

# 6. 200 - Successful operation.
# 7. 201 - New resource created.
# 8. 202 - Accepted but not completed.
# 9. 204 - Successful operation without response body.

# 10. 301 - Permanent redirect.
# 11. 302 - Temporary redirect.
# 12. 303 - See Other, usually retrieve with GET.
# 13. 307 - Temporary redirect, preserves method.
# 14. 308 - Permanent redirect, preserves method.
# 15. 304 - Cached representation is still valid.

# 16. 400 - Bad request.
# 17. 401 - Missing or invalid authentication.
# 18. 403 - Operation forbidden.
# 19. 404 - Resource not found.
# 20. 405 - HTTP method not allowed.
# 21. 409 - Conflict with existing resource state.
# 22. 422 - Request validation failure.
# 23. 429 - Too many requests.

# 24. 500 - Unexpected internal server failure.
# 25. 502 - Invalid upstream response.
# 26. 503 - Temporary service unavailability.
# 27. 504 - Upstream service timeout.

# 28. Use status constants for readable code.

# 29. Raise HTTPException instead of returning it.

# 30. A JSON status_code field does not set HTTP status.

# 31. Response.status_code allows dynamic status codes.

# 32. Returning JSONResponse directly bypasses
#     automatic response model validation.

# 33. responses={} documents additional responses.

# 34. HTTP 204 and 304 must not contain response bodies.

# 35. FastAPI normally generates 405 and 422
#     automatically.

# 36. Invalid response model data normally causes 500.

# 37. Authentication answers: Who are you?
#     Authorization answers: What can you access?

# 38. Retry-After can communicate retry timing.

# 39. A 202 status does not start background processing.

# 40. Use HTTP status codes consistently with the
#     actual outcome of your business logic.