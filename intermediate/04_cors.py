from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from uuid import uuid4

import os
import time

app = FastAPI(title="FastAPI - CORS")


# ==========================================================
# SHARED DATA
# ==========================================================

students = [
    {"id": 1, "name": "Ali", "grade": 8},
    {"id": 2, "name": "Sara", "grade": 7},
    {"id": 3, "name": "Ahmed", "grade": 8},
]


class StudentCreate(BaseModel):

    name: str
    grade: int


# ==========================================================
# 01. WITHOUT CORS
# ==========================================================

no_cors_app = FastAPI()


@no_cors_app.get("/students")
def no_cors_students():

    return students


app.mount("/no-cors", no_cors_app)


# GET /no-cors/students
#
# Postman and cURL can access the API.
# Cross-origin browser JavaScript cannot read the
# response without appropriate CORS permission.


# ==========================================================
# 02. BASIC CORS IMPLEMENTATION
# ==========================================================

basic_app = FastAPI()


basic_app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"])


@basic_app.get("/students")
def basic_students():

    return students


app.mount("/basic", basic_app)


# GET /basic/students
#
# Allowed frontend:
# http://localhost:3000
#
# Response header:
# Access-Control-Allow-Origin: http://localhost:3000


# ==========================================================
# 03. MULTIPLE ALLOWED ORIGINS
# ==========================================================

multiple_app = FastAPI()


multiple_app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "https://school.example.com",
    ],
)


@multiple_app.get("/students")
def multiple_students():

    return students


app.mount("/multiple-origins", multiple_app)


# GET /multiple-origins/students
#
# Supports multiple trusted frontend origins.
# Origins must match protocol, host and port.


# ==========================================================
# 04. ALLOW ALL ORIGINS
# ==========================================================

public_app = FastAPI()


public_app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=False, allow_methods=["GET"]
)


@public_app.get("/subjects")
def public_subjects():

    return ["Mathematics", "Science", "English"]


app.mount("/public", public_app)


# GET /public/subjects
#
# Access-Control-Allow-Origin: *
#
# Suitable for intentionally public,
# non-credentialed resources.
#
# Not a recommended configuration for private APIs.


# ==========================================================
# 05. ALLOW SPECIFIC HTTP METHODS
# ==========================================================

methods_app = FastAPI()


methods_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@methods_app.get("/students")
def methods_students():

    return students


@methods_app.post("/students", status_code=201)
def methods_create(data: StudentCreate):

    return {"id": 100, **data.model_dump()}


@methods_app.delete("/students/{student_id}")
def methods_delete(student_id: int):

    # Simulated deletion.

    return {"deleted_id": student_id}


app.mount("/methods", methods_app)


# GET /methods/students
# POST /methods/students
#
# Cross-origin DELETE preflight will be rejected.
#
# However, the DELETE endpoint still exists.
# Postman or cURL can call it directly.
#
# CORS is NOT HTTP method authorization.


# ==========================================================
# 06. ALLOW ALL STANDARD METHODS
# ==========================================================

all_methods_app = FastAPI()


all_methods_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["Content-Type"],
)


@all_methods_app.put("/students/{student_id}")
def update_student(student_id: int, data: StudentCreate):

    return {"id": student_id, **data.model_dump()}


app.mount("/all-methods", all_methods_app)


# PUT /all-methods/students/1
#
# Body:
# {"name": "Ali", "grade": 9}
#
# Browser can perform PUT after successful preflight.
# allow_methods does not create new endpoints.


# ==========================================================
# 07. ALLOW CUSTOM REQUEST HEADERS
# ==========================================================

headers_app = FastAPI()


headers_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type", "X-Client-ID"],
)


@headers_app.get("/students")
def headers_students(request: Request):

    return {"client_id": request.headers.get("X-Client-ID"), "students": students}


app.mount("/headers", headers_app)


# GET /headers/students
#
# Request headers:
# Authorization: Bearer example-token
# X-Client-ID: school-app
#
# Browser normally performs preflight.
#
# Allowing Authorization does not validate the token.


# ==========================================================
# 08. ALLOW ALL REQUEST HEADERS
# ==========================================================

all_headers_app = FastAPI()


all_headers_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@all_headers_app.get("/students")
def all_headers_students():

    return students


app.mount("/all-headers", all_headers_app)


# GET /all-headers/students
#
# CORS middleware permits requested header names.
# Browser restrictions on forbidden headers still apply.


# ==========================================================
# 09. CREDENTIALS AND COOKIES
# ==========================================================

credentials_app = FastAPI()


credentials_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@credentials_app.post("/demo-cookie")
def set_demo_cookie(response: Response):

    # Local HTTP teaching example.
    # This is NOT an authentication session.

    response.set_cookie(
        key="school_demo", value="example", httponly=True, secure=False, samesite="lax"
    )

    return {"message": "Demo cookie created"}


@credentials_app.get("/profile")
def credentials_profile(request: Request):

    return {"cookie_present": (request.cookies.get("school_demo") is not None)}


app.mount("/credentials", credentials_app)


# POST /credentials/demo-cookie
# GET /credentials/profile
#
# Frontend Fetch:
# credentials: "include"
#
# Axios:
# withCredentials: true
#
# Use localhost for both frontend and backend.
# Different ports are cross-origin but can be same-site.
#
# Production cookies require appropriate security
# attributes, session validation and CSRF protection.


# ==========================================================
# 10. EXPOSE CUSTOM RESPONSE HEADERS
# ==========================================================

expose_app = FastAPI()


expose_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    expose_headers=["X-Request-ID", "X-Duration-MS"],
)


@expose_app.get("/students")
def expose_students(response: Response):

    response.headers["X-Request-ID"] = str(uuid4())

    response.headers["X-Duration-MS"] = "10.50"

    return students


app.mount("/expose", expose_app)


# GET /expose/students
#
# Frontend:
# response.headers.get("X-Request-ID")
# response.headers.get("X-Duration-MS")
#
# These headers are accessible to cross-origin JS
# because they are explicitly exposed.
#
# Duration value is simulated.


# ==========================================================
# 11. PREFLIGHT REQUEST AND CACHE
# ==========================================================

preflight_app = FastAPI()


preflight_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
    max_age=600,
)


@preflight_app.post("/students", status_code=201)
def preflight_create(data: StudentCreate):

    return {"id": 100, **data.model_dump()}


app.mount("/preflight", preflight_app)


# OPTIONS /preflight/students
#
# Request headers:
# Origin: http://localhost:3000
# Access-Control-Request-Method: POST
# Access-Control-Request-Headers: content-type
#
# Expected response:
# HTTP 200
# Access-Control-Max-Age: 600
#
# Browser then sends actual POST request.
#
# No manual OPTIONS endpoint is required.


# ==========================================================
# 12. ALLOW ORIGIN REGEX
# ==========================================================

regex_app = FastAPI()


regex_app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=(r"https://[a-z0-9-]+\.school\.example\.com"),
    allow_methods=["GET"],
)


@regex_app.get("/students")
def regex_students():

    return students


app.mount("/regex", regex_app)


# GET /regex/students
#
# Allowed:
# https://admin.school.example.com
# https://student.school.example.com
#
# Not allowed:
# https://unknown.example.com
#
# Only use regex for trusted domains.


# ==========================================================
# 13. ENVIRONMENT-BASED CONFIGURATION
# ==========================================================

environment_app = FastAPI()


allowed_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]


environment_app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@environment_app.get("/students")
def environment_students():

    return students


app.mount("/environment", environment_app)


# GET /environment/students
#
# Configure environment variable before startup:
#
# CORS_ORIGINS=http://localhost:3000,http://localhost:5173
#
# If variable is missing, no origins are allowed.
# Same-origin requests are not affected.


# ==========================================================
# 14. CORS WITH CUSTOM MIDDLEWARE
# ==========================================================

tracking_app = FastAPI()


@tracking_app.middleware("http")
async def track_request(request: Request, call_next):

    request_id = str(uuid4())

    start = time.perf_counter()

    response = await call_next(request)

    duration = (time.perf_counter() - start) * 1000

    response.headers["X-Request-ID"] = request_id

    response.headers["X-Duration-MS"] = f"{duration:.2f}"

    return response


# Register CORS after tracking middleware.
# CORS becomes the outermost user middleware.

tracking_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["GET"],
    expose_headers=["X-Request-ID", "X-Duration-MS"],
)


@tracking_app.get("/students")
def tracking_students():

    return students


app.mount("/tracking", tracking_app)


# GET /tracking/students
#
# Browser can read request ID and duration headers.
#
# CORS preflight may be handled before reaching
# the inner tracking middleware.


# ==========================================================
# 15. GLOBAL CORS ENFORCEMENT
# ==========================================================

error_api = FastAPI()


@error_api.get("/students")
def error_students():

    return students


@error_api.get("/failure")
def simulate_failure():

    raise RuntimeError("Simulated server error")


# Wrap the entire FastAPI application.
# This places CORS outside its internal error middleware.

global_cors_app = CORSMiddleware(
    app=error_api, allow_origins=["http://localhost:3000"], allow_methods=["GET"]
)


app.mount("/global-cors", global_cors_app)


# GET /global-cors/students
# HTTP 200
#
# GET /global-cors/failure
# HTTP 500
#
# With an allowed Origin header, CORS can decorate
# the error response generated by the inner app.


# ==========================================================
# 16. RECOMMENDED PRIVATE API CONFIGURATION
# ==========================================================

production_app = FastAPI()


production_app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://school.example.com", "https://admin.school.example.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Client-ID"],
    expose_headers=["X-Request-ID", "X-Duration-MS"],
    max_age=600,
)


@production_app.get("/students")
def production_students():

    return students


app.mount("/production", production_app)


# GET /production/students
#
# Explicit trusted origins.
# Explicit methods and request headers.
# Expose only necessary response headers.
#
# This demonstrates production-style CORS.
# Actual authentication and authorization must
# be implemented separately.


# ==========================================================
# 17. HOME PAGE
# ==========================================================


@app.get("/")
def home():

    return {
        "message": "FastAPI CORS Examples",
        "examples": [
            "/no-cors/students",
            "/basic/students",
            "/multiple-origins/students",
            "/public/subjects",
            "/methods/students",
            "/all-methods/docs",
            "/headers/students",
            "/all-headers/students",
            "/credentials/docs",
            "/expose/students",
            "/preflight/docs",
            "/regex/students",
            "/environment/students",
            "/tracking/students",
            "/global-cors/failure",
            "/production/students",
        ],
    }


# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. CORS means Cross-Origin Resource Sharing.

# 2. Origin = protocol + host + port.

# 3. URL path is not part of an origin.

# 4. Different ports mean different origins.

# 5. localhost and 127.0.0.1 are different hosts.

# 6. Same-origin policy is a browser security mechanism.

# 7. CORS selectively relaxes browser restrictions.

# 8. CORS is enforced by browsers.

# 9. Postman and cURL do not enforce browser CORS.

# 10. CORSMiddleware configures CORS in FastAPI.

# 11. allow_origins specifies permitted origins.

# 12. allow_methods specifies permitted preflight methods.

# 13. allow_headers specifies permitted request headers.

# 14. expose_headers exposes additional response headers.

# 15. allow_credentials permits credentialed CORS access.

# 16. Use explicit origins for credentialed applications.

# 17. max_age controls preflight cache duration.

# 18. max_age is measured in seconds.

# 19. allow_origin_regex supports matching origins.

# 20. Simple requests do not require preflight.

# 21. Preflight uses the HTTP OPTIONS method.

# 22. JSON POST normally triggers preflight.

# 23. Authorization headers normally trigger preflight.

# 24. GET can also trigger preflight.

# 25. CORSMiddleware handles CORS preflight automatically.

# 26. A failed preflight prevents the actual request.

# 27. A simple request may execute on the server even
#     when the browser blocks access to its response.

# 28. CORS is not authentication.

# 29. CORS is not authorization.

# 30. CORS alone does not prevent CSRF.

# 31. Fetch uses credentials="include" for cross-origin
#     cookie inclusion, subject to browser policies.

# 32. Axios uses withCredentials=true.

# 33. Use environment-specific trusted origin lists.

# 34. Do not use no-cors mode to solve JSON API errors.

# 35. Outer CORS wrapping can cover error responses.

# 36. CORS does not create or remove HTTP endpoints.

# 37. Same-origin and same-site are different concepts.

# 38. Vary: Origin helps caches distinguish responses
#     when the allowed origin varies.
