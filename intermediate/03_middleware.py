from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.datastructures import MutableHeaders
from typing import Annotated
from uuid import uuid4

import time
import logging
import asyncio

app = FastAPI(title="FastAPI - Middleware")

logger = logging.getLogger("uvicorn.error")

students = [
    {"id": 1, "name": "Ali", "grade": 8},
    {"id": 2, "name": "Sara", "grade": 7},
    {"id": 3, "name": "Ahmed", "grade": 8},
]


# ==========================================================
# 01. BASIC MIDDLEWARE
# ==========================================================

basic_app = FastAPI()


@basic_app.middleware("http")
async def basic_middleware(request: Request, call_next):

    # Executes before downstream processing.

    print("Before endpoint")

    response = await call_next(request)

    # Executes when downstream response is available.

    print("After endpoint")

    return response


@basic_app.get("/students")
def basic_students():

    print("Inside endpoint")

    return students


app.mount("/basic", basic_app)


# GET /basic/students
#
# Console:
# Before endpoint
# Inside endpoint
# After endpoint


# ==========================================================
# 02. ACCESS REQUEST INFORMATION
# ==========================================================

request_app = FastAPI()


@request_app.middleware("http")
async def request_information(request: Request, call_next):

    # Access incoming HTTP request information.

    print("Method:", request.method)

    print("Path:", request.url.path)

    print("Query:", request.query_params)

    print("User agent:", request.headers.get("user-agent"))

    return await call_next(request)


@request_app.get("/students")
def request_students(grade: int | None = None):

    return [
        student for student in students if grade is None or student["grade"] == grade
    ]


app.mount("/request", request_app)


# GET /request/students?grade=8
#
# Console:
# Method: GET
# Path: /request/students
# Query: grade=8
#
# Returns Ali and Ahmed.


# ==========================================================
# 03. ADD CUSTOM RESPONSE HEADERS
# ==========================================================

headers_app = FastAPI()


@headers_app.middleware("http")
async def add_headers(request: Request, call_next):

    response = await call_next(request)

    # Modify the outgoing response headers.

    response.headers["X-App-Name"] = "School API"

    response.headers["X-API-Version"] = "1.0"

    return response


@headers_app.get("/students")
def header_students():

    return students


app.mount("/headers", headers_app)


# GET /headers/students
#
# Response headers:
# X-App-Name: School API
# X-API-Version: 1.0


# ==========================================================
# 04. MEASURE API PROCESSING TIME
# ==========================================================

timing_app = FastAPI()


@timing_app.middleware("http")
async def measure_time(request: Request, call_next):

    start_time = time.perf_counter()

    response = await call_next(request)

    process_time = time.perf_counter() - start_time

    response.headers["X-Process-Time"] = str(process_time)

    return response


@timing_app.get("/students")
async def timed_students():

    # Simulate asynchronous database processing.

    await asyncio.sleep(0.2)

    return students


app.mount("/timing", timing_app)


# GET /timing/students
#
# Example response header:
# X-Process-Time: 0.201
#
# Time is measured in seconds.
# Actual duration varies.


# ==========================================================
# 05. REQUEST LOGGING
# ==========================================================

logging_app = FastAPI()


@logging_app.middleware("http")
async def log_requests(request: Request, call_next):

    start = time.perf_counter()

    response = await call_next(request)

    duration = (time.perf_counter() - start) * 1000

    logger.info(
        "%s %s | Status: %s | Duration: %.2f ms",
        request.method,
        request.url.path,
        response.status_code,
        duration,
    )

    return response


@logging_app.get("/students")
def logged_students():

    return students


app.mount("/logging", logging_app)


# GET /logging/students
#
# Example console output:
# GET /logging/students | Status: 200 | Duration: 2.10 ms
#
# Avoid logging passwords, tokens and sensitive data.


# ==========================================================
# 06. REQUEST STATE
# ==========================================================

state_app = FastAPI()


@state_app.middleware("http")
async def add_request_state(request: Request, call_next):

    # Store information for this particular request.

    request.state.school = "ABC School"

    request.state.city = "Dubai"

    return await call_next(request)


@state_app.get("/students")
def state_students(request: Request):

    # Access information created by middleware.

    return {
        "school": request.state.school,
        "city": request.state.city,
        "students": students,
    }


app.mount("/state", state_app)


# GET /state/students
#
# {
#     "school": "ABC School",
#     "city": "Dubai",
#     "students": [...]
# }


# ==========================================================
# 07. APPLICATION STATE VS REQUEST STATE
# ==========================================================

shared_app = FastAPI()


# Shared across requests in this application instance.

shared_app.state.school = "ABC School"


@shared_app.middleware("http")
async def add_unique_id(request: Request, call_next):

    # Unique to the current request.

    request.state.request_id = str(uuid4())

    return await call_next(request)


@shared_app.get("/info")
def shared_information(request: Request):

    return {"school": request.app.state.school, "request_id": request.state.request_id}


app.mount("/shared-state", shared_app)


# GET /shared-state/info
#
# School remains the same across requests.
# Request ID changes for every request.
#
# Never store request-specific user data in app.state.


# ==========================================================
# 08. REQUEST ID / CORRELATION ID
# ==========================================================

tracking_app = FastAPI()


@tracking_app.middleware("http")
async def track_request(request: Request, call_next):

    request_id = str(uuid4())

    request.state.request_id = request_id

    logger.info("Request started: %s", request_id)

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id

    logger.info("Request completed: %s", request_id)

    return response


@tracking_app.get("/students")
def tracked_students(request: Request):

    logger.info("Fetching students: %s", request.state.request_id)

    return {"request_id": request.state.request_id, "students": students}


app.mount("/tracking", tracking_app)


# GET /tracking/students
#
# Response header:
# X-Request-ID: <generated UUID>
#
# Same ID appears in middleware and endpoint logs.


# ==========================================================
# 09. MULTIPLE MIDDLEWARE EXECUTION ORDER
# ==========================================================

order_app = FastAPI()


@order_app.middleware("http")
async def middleware_a(request: Request, call_next):

    print("A - Before")

    response = await call_next(request)

    print("A - After")

    return response


@order_app.middleware("http")
async def middleware_b(request: Request, call_next):

    print("B - Before")

    response = await call_next(request)

    print("B - After")

    return response


@order_app.get("/students")
def order_students():

    print("Endpoint")

    return students


app.mount("/order", order_app)


# GET /order/students
#
# Console:
# B - Before
# A - Before
# Endpoint
# A - After
# B - After
#
# Last registered middleware is outermost.


# ==========================================================
# 10. EARLY RESPONSE / MAINTENANCE MODE
# ==========================================================

maintenance_app = FastAPI()

maintenance_app.state.enabled = True


@maintenance_app.middleware("http")
async def maintenance_check(request: Request, call_next):

    # Return an early response without executing endpoint.
    # Allow the health endpoint during maintenance.

    if request.app.state.enabled and request.url.path != "/maintenance/health":

        return JSONResponse(
            status_code=503,
            content={"detail": "Application under maintenance"},
            headers={"Retry-After": "60"},
        )

    return await call_next(request)


@maintenance_app.get("/students")
def maintenance_students():

    return students


@maintenance_app.get("/health")
def health():

    return {"status": "healthy"}


app.mount("/maintenance", maintenance_app)


# GET /maintenance/students
# HTTP 503 - Application under maintenance.
#
# GET /maintenance/health
# HTTP 200 - {"status": "healthy"}
#
# Set maintenance_app.state.enabled = False
# to disable maintenance mode.
#
# The health path assumes the mount prefix above.


# ==========================================================
# 11. CHECK REQUEST HEADERS
# ==========================================================

client_app = FastAPI()


@client_app.middleware("http")
async def check_client(request: Request, call_next):

    client_name = request.headers.get("X-Client")

    if client_name != "school-app":

        # Return JSONResponse directly from middleware.

        return JSONResponse(status_code=403, content={"detail": "Invalid client"})

    return await call_next(request)


@client_app.get("/students")
def client_students():

    return students


app.mount("/client", client_app)


# GET /client/students
#
# Required header:
# X-Client: school-app
#
# Valid header: HTTP 200.
# Missing or invalid header: HTTP 403.
#
# This is a teaching example, NOT secure authentication.
# Clients can easily supply arbitrary headers.


# ==========================================================
# 12. EXCEPTION LOGGING
# ==========================================================

error_app = FastAPI()


@error_app.middleware("http")
async def log_errors(request: Request, call_next):

    try:

        return await call_next(request)

    except Exception:

        logger.exception("Unexpected error at %s", request.url.path)

        # Preserve normal framework error handling.

        raise


@error_app.get("/failure")
def simulate_failure():

    raise RuntimeError("Simulated internal failure")


app.mount("/errors", error_app)


# GET /errors/failure
#
# HTTP 500 - Internal Server Error.
#
# Detailed exception is logged on the server.
# Do not expose internal error details to clients.


# ==========================================================
# 13. CLASS-BASED MIDDLEWARE
# ==========================================================

class_app = FastAPI()


class CustomHeaderMiddleware(BaseHTTPMiddleware):

    def __init__(self, app, app_name: str):

        super().__init__(app)

        self.app_name = app_name

    async def dispatch(self, request: Request, call_next):

        response = await call_next(request)

        response.headers["X-App-Name"] = self.app_name

        return response


class_app.add_middleware(CustomHeaderMiddleware, app_name="School Management API")


@class_app.get("/students")
def class_students():

    return students


app.mount("/class-based", class_app)


# GET /class-based/students
#
# X-App-Name: School Management API
#
# __init__ configures middleware.
# dispatch processes each request.


# ==========================================================
# 14. REUSABLE CLASS-BASED TIMING MIDDLEWARE
# ==========================================================


class TimingMiddleware(BaseHTTPMiddleware):

    def __init__(self, app, header_name: str = "X-Duration-MS"):

        super().__init__(app)

        self.header_name = header_name

    async def dispatch(self, request: Request, call_next):

        start = time.perf_counter()

        response = await call_next(request)

        duration = (time.perf_counter() - start) * 1000

        response.headers[self.header_name] = f"{duration:.2f}"

        return response


class_timing_app = FastAPI()


class_timing_app.add_middleware(TimingMiddleware, header_name="X-Processing-MS")


@class_timing_app.get("/students")
def class_timed_students():

    return students


app.mount("/class-timing", class_timing_app)


# GET /class-timing/students
#
# Example response header:
# X-Processing-MS: 1.24
#
# Same class can be reused with different configurations.


# ==========================================================
# 15. BASIC PURE ASGI MIDDLEWARE
# ==========================================================

asgi_app = FastAPI()


class SimpleASGIMiddleware:

    def __init__(self, app):

        self.app = app

    async def __call__(self, scope, receive, send):

        # Pass non-HTTP connections through unchanged.

        if scope["type"] != "http":

            await self.app(scope, receive, send)

            return

        print("ASGI - Before")

        await self.app(scope, receive, send)

        print("ASGI - After")


asgi_app.add_middleware(SimpleASGIMiddleware)


@asgi_app.get("/students")
def asgi_students():

    print("Endpoint")

    return students


app.mount("/asgi", asgi_app)


# GET /asgi/students
#
# Console:
# ASGI - Before
# Endpoint
# ASGI - After
#
# Pure ASGI uses scope, receive and send.


# ==========================================================
# 16. MODIFY RESPONSE HEADERS USING ASGI
# ==========================================================

asgi_headers_app = FastAPI()


class ASGIHeaderMiddleware:

    def __init__(self, app):

        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":

            await self.app(scope, receive, send)

            return

        async def send_wrapper(message):

            # Headers must be modified before response starts.

            if message["type"] == "http.response.start":

                headers = MutableHeaders(scope=message)

                headers["X-App-Name"] = "School API"

            await send(message)

        await self.app(scope, receive, send_wrapper)


asgi_headers_app.add_middleware(ASGIHeaderMiddleware)


@asgi_headers_app.get("/students")
def asgi_header_students():

    return students


app.mount("/asgi-headers", asgi_headers_app)


# GET /asgi-headers/students
#
# X-App-Name: School API
#
# Intercepts the ASGI response-start message.


# ==========================================================
# 17. PURE ASGI RESPONSE BODY TIMING
# ==========================================================

asgi_timing_app = FastAPI()


class FullResponseTimingMiddleware:

    def __init__(self, app):

        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":

            await self.app(scope, receive, send)

            return

        start = time.perf_counter()

        async def send_wrapper(message):

            await send(message)

            # Final HTTP response body message.

            if message["type"] == "http.response.body" and not message.get(
                "more_body", False
            ):

                duration = (time.perf_counter() - start) * 1000

                logger.info("Response body sent in %.2f ms", duration)

        await self.app(scope, receive, send_wrapper)


asgi_timing_app.add_middleware(FullResponseTimingMiddleware)


@asgi_timing_app.get("/students")
def full_timing_students():

    return students


app.mount("/asgi-timing", asgi_timing_app)


# GET /asgi-timing/students
#
# Logs time until the final response body message
# has been passed to the server.
#
# Does not measure when the client receives all bytes.


# ==========================================================
# 18. MIDDLEWARE WITH DEPENDENCY INJECTION
# ==========================================================

combined_app = FastAPI()


@combined_app.middleware("http")
async def create_request_id(request: Request, call_next):

    request.state.request_id = str(uuid4())

    response = await call_next(request)

    response.headers["X-Request-ID"] = request.state.request_id

    return response


def get_request_id(request: Request):

    # Dependency reads data created by middleware.

    return request.state.request_id


RequestIdDep = Annotated[str, Depends(get_request_id)]


@combined_app.get("/students")
def combined_students(request_id: RequestIdDep):

    return {"request_id": request_id, "students": students}


app.mount("/combined", combined_app)


# GET /combined/students
#
# Execution:
# Middleware -> Dependency -> Endpoint -> Middleware
#
# Middleware generates request ID.
# Dependency provides it to the endpoint.


# ==========================================================
# 19. PRODUCTION-STYLE OBSERVABILITY MIDDLEWARE
# ==========================================================

observability_app = FastAPI()


class ObservabilityMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        request_id = str(uuid4())

        request.state.request_id = request_id

        start = time.perf_counter()

        try:

            response = await call_next(request)

        except Exception:

            logger.exception(
                "Request failed | ID: %s | Path: %s", request_id, request.url.path
            )

            raise

        duration = (time.perf_counter() - start) * 1000

        response.headers["X-Request-ID"] = request_id

        response.headers["X-Duration-MS"] = f"{duration:.2f}"

        logger.info(
            "ID=%s Method=%s Path=%s Status=%s Duration=%.2fms",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            duration,
        )

        return response


observability_app.add_middleware(ObservabilityMiddleware)


@observability_app.get("/students")
def observable_students(request: Request):

    return {"request_id": request.state.request_id, "students": students}


app.mount("/observability", observability_app)


# GET /observability/students
#
# Combines:
# 1. Request tracking.
# 2. Request logging.
# 3. Performance measurement.
# 4. Error logging.
# 5. Response headers.
#
# Simplified production-style example.
# Unhandled server errors may bypass header modification.


# ==========================================================
# 20. HOME PAGE - EXAMPLE DIRECTORY
# ==========================================================


@app.get("/")
def home():

    return {
        "message": "FastAPI Middleware Examples",
        "examples": [
            "/basic/students",
            "/request/students?grade=8",
            "/headers/students",
            "/timing/students",
            "/logging/students",
            "/state/students",
            "/shared-state/info",
            "/tracking/students",
            "/order/students",
            "/maintenance/students",
            "/maintenance/health",
            "/client/students",
            "/errors/failure",
            "/class-based/students",
            "/class-timing/students",
            "/asgi/students",
            "/asgi-headers/students",
            "/asgi-timing/students",
            "/combined/students",
            "/observability/students",
        ],
    }


# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. Middleware intercepts requests and responses.

# 2. Middleware handles cross-cutting concerns.

# 3. @app.middleware("http") registers HTTP middleware.

# 4. request contains incoming HTTP information.

# 5. call_next passes control downstream.

# 6. Code before call_next runs before downstream processing.

# 7. Code after call_next runs when a response is available.

# 8. Return the response from middleware.

# 9. Middleware can modify outgoing response headers.

# 10. Middleware can return an early response.

# 11. If call_next is skipped, downstream endpoints
#     do not execute.

# 12. Last registered user middleware is outermost.

# 13. Responses travel through middleware in reverse order.

# 14. request.state stores request-specific information.

# 15. app.state stores application-instance information.

# 16. Never store current users in shared application state.

# 17. time.perf_counter measures elapsed time.

# 18. Request IDs help correlate logs.

# 19. Prefer logging over print in production.

# 20. Do not log passwords or authorization tokens.

# 21. Return JSONResponse for expected middleware rejections.

# 22. HTTPException is normally handled inside routing
#     and endpoint processing, not outer user middleware.

# 23. BaseHTTPMiddleware uses dispatch().

# 24. app.add_middleware registers middleware classes.

# 25. ASGI means Asynchronous Server Gateway Interface.

# 26. Pure ASGI uses scope, receive and send.

# 27. scope contains connection metadata.

# 28. receive receives incoming ASGI messages.

# 29. send sends outgoing ASGI messages.

# 30. http.response.start contains status and headers.

# 31. http.response.body contains response body chunks.

# 32. call_next timing may not include complete streaming.

# 33. Middleware is different from dependency injection.

# 34. Dependencies are better for endpoint-specific
#     authentication, permissions and resource injection.

# 35. Avoid blocking operations inside async middleware.

# 36. Avoid unnecessarily reading or buffering large bodies.

# 37. Keep request-specific variables local to each call.

# 38. Do not store request-specific data on shared
#     middleware instance attributes.

# 39. Mounted applications can have their own middleware.

# 40. Middleware should normally call downstream once
#     or return an early response.
