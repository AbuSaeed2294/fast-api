
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import (
    RequestValidationError,
    ResponseValidationError
)
from starlette.exceptions import (
    HTTPException as StarletteHTTPException
)
from pydantic import BaseModel, Field, ValidationError
import logging


app = FastAPI(
    title="FastAPI - Exception Handling",
    debug=False
)

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# ==========================================================
# 01. BASIC TRY AND EXCEPT
# ==========================================================

@app.get("/examples/try-except")
def basic_exception(a: int, b: int):

    try:

        return {"result": a / b}

    except ZeroDivisionError:

        # Catch a specific Python exception.

        raise HTTPException(
            status_code=400,
            detail="Cannot divide by zero"
        )


# GET /examples/try-except?a=10&b=2
# HTTP 200
# {"result": 5.0}

# GET /examples/try-except?a=10&b=0
# HTTP 400
# Message: Cannot divide by zero


# ==========================================================
# 02. MULTIPLE EXCEPT BLOCKS
# ==========================================================

@app.get("/examples/multiple-exceptions")
def multiple_exceptions(value: str):

    try:

        number = int(value)

        return {"result": 100 / number}

    except ValueError:

        # Handle invalid type conversion.

        raise HTTPException(
            status_code=400,
            detail="Invalid number"
        )

    except ZeroDivisionError:

        # Handle division by zero.

        raise HTTPException(
            status_code=400,
            detail="Cannot divide by zero"
        )


# GET /examples/multiple-exceptions?value=5
# HTTP 200
# {"result": 20.0}

# GET /examples/multiple-exceptions?value=hello
# HTTP 400 - Invalid number

# GET /examples/multiple-exceptions?value=0
# HTTP 400 - Cannot divide by zero


# ==========================================================
# 03. GROUPING MULTIPLE EXCEPTIONS
# ==========================================================

@app.get("/examples/grouped-exceptions")
def grouped_exceptions(value: str):

    try:

        return {"result": 100 / int(value)}

    except (ValueError, ZeroDivisionError):

        # Multiple exceptions share the same handler.

        raise HTTPException(
            status_code=400,
            detail="Invalid calculation"
        )


# GET /examples/grouped-exceptions?value=hello
# HTTP 400

# GET /examples/grouped-exceptions?value=0
# HTTP 400


# ==========================================================
# 04. TRY, EXCEPT, ELSE AND FINALLY
# ==========================================================

@app.get("/examples/try-else-finally")
def try_else_finally(a: int, b: int):

    try:

        result = a / b

    except ZeroDivisionError:

        raise HTTPException(
            status_code=400,
            detail="Cannot divide by zero"
        )

    else:

        # Executes if try completes normally.

        return {"result": result}

    finally:

        # Executes before returning or propagating
        # an exception during normal Python unwinding.
        # Commonly used for resource cleanup.

        logger.info("Calculation finished")


# GET /examples/try-else-finally?a=10&b=2
# HTTP 200
# {"result": 5.0}

# GET /examples/try-else-finally?a=10&b=0
# HTTP 400

# In both cases, the finally block executes.


# ==========================================================
# 05. RAISING HTTPException
# ==========================================================

@app.get("/examples/http-exception")
def http_exception():

    # Stops normal endpoint execution.
    # FastAPI converts the exception into an HTTP response.

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )


# GET /examples/http-exception
# HTTP 404

# IMPORTANT:
# Use raise HTTPException, not return HTTPException.


# ==========================================================
# 06. HTTPException WITH STRUCTURED DETAILS
# ==========================================================

@app.get("/examples/structured-detail")
def structured_detail():

    # detail can contain JSON-compatible data.

    raise HTTPException(
        status_code=404,
        detail={
            "code": "STUDENT_NOT_FOUND",
            "message": "Student does not exist",
            "student_id": 99
        }
    )


# GET /examples/structured-detail
# HTTP 404

# Our custom HTTP handler preserves structured
# information inside the details field.


# ==========================================================
# 07. HTTPException WITH CUSTOM HEADERS
# ==========================================================

@app.get("/examples/exception-headers")
def exception_headers():

    # Authentication error with a challenge header.

    raise HTTPException(
        status_code=401,
        detail="Authentication required",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )


# GET /examples/exception-headers
# HTTP 401

# Response header:
# WWW-Authenticate: Bearer


# ==========================================================
# 08. CUSTOM PYTHON EXCEPTION
# ==========================================================

class StudentNotFoundError(Exception):

    def __init__(self, student_id: int):

        self.student_id = student_id

        super().__init__(
            f"Student {student_id} not found"
        )


students = {
    1: {"id": 1, "name": "Ali"},
    2: {"id": 2, "name": "Sara"}
}


def find_student(student_id: int):

    # Business logic independent of FastAPI.

    student = students.get(student_id)

    if student is None:

        raise StudentNotFoundError(student_id)

    return student


# ==========================================================
# 09. GLOBAL CUSTOM EXCEPTION HANDLER
# ==========================================================

@app.exception_handler(StudentNotFoundError)
async def student_not_found_handler(
    request: Request,
    exc: StudentNotFoundError
):

    # Automatically handles this exception
    # when it propagates out of an endpoint.

    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "code": "STUDENT_NOT_FOUND",
            "message": str(exc)
        }
    )


@app.get("/examples/custom-exception/{student_id}")
def custom_exception(student_id: int):

    # No local try-except block is required.

    return find_student(student_id)


# GET /examples/custom-exception/1
# HTTP 200
# {"id": 1, "name": "Ali"}

# GET /examples/custom-exception/99
# HTTP 404
# {
#     "success": false,
#     "code": "STUDENT_NOT_FOUND",
#     "message": "Student 99 not found"
# }


# ==========================================================
# 10. REUSABLE BASE EXCEPTION CLASS
# ==========================================================

class AppException(Exception):

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str
    ):

        self.status_code = status_code
        self.code = code
        self.message = message

        super().__init__(message)


# ==========================================================
# 11. SPECIALIZED APPLICATION EXCEPTIONS
# ==========================================================

class ResourceNotFoundError(AppException):

    def __init__(self, resource: str):

        super().__init__(
            status_code=404,
            code="RESOURCE_NOT_FOUND",
            message=f"{resource} not found"
        )


class ConflictError(AppException):

    def __init__(self, message: str):

        super().__init__(
            status_code=409,
            code="RESOURCE_CONFLICT",
            message=message
        )


class PermissionDeniedError(AppException):

    def __init__(self):

        super().__init__(
            status_code=403,
            code="PERMISSION_DENIED",
            message="Access denied"
        )


class UpstreamTimeoutError(AppException):

    def __init__(self):

        super().__init__(
            status_code=504,
            code="UPSTREAM_TIMEOUT",
            message="External service timed out"
        )


# ==========================================================
# 12. CONSISTENT PYDANTIC ERROR RESPONSE MODEL
# ==========================================================

class ErrorDetail(BaseModel):

    field: str
    message: str
    type: str | None = None


class ErrorResponse(BaseModel):

    success: bool = False

    code: str

    message: str

    errors: list[ErrorDetail] | None = None

    details: dict | list | None = None


def create_error_response(
    status_code: int,
    code: str,
    message: str,
    errors: list[ErrorDetail] | None = None,
    details: dict | list | None = None,
    headers: dict[str, str] | None = None
):

    # Reusable function to generate consistent errors.

    error = ErrorResponse(
        code=code,
        message=message,
        errors=errors,
        details=details
    )

    return JSONResponse(
        status_code=status_code,
        content=error.model_dump(
            mode="json",
            exclude_none=True
        ),
        headers=headers
    )


# ==========================================================
# 13. ONE HANDLER FOR MULTIPLE CUSTOM EXCEPTIONS
# ==========================================================

@app.exception_handler(AppException)
async def app_exception_handler(
    request: Request,
    exc: AppException
):

    # Handles AppException and its subclasses.
    # More specific registered handlers take priority.

    return create_error_response(
        status_code=exc.status_code,
        code=exc.code,
        message=exc.message
    )


@app.get("/examples/resource-not-found")
def resource_not_found():

    raise ResourceNotFoundError("Teacher")


@app.get("/examples/conflict")
def resource_conflict():

    raise ConflictError("Email already registered")


@app.get("/examples/permission-denied")
def permission_denied():

    raise PermissionDeniedError()


# GET /examples/resource-not-found
# HTTP 404
# {
#     "success": false,
#     "code": "RESOURCE_NOT_FOUND",
#     "message": "Teacher not found"
# }

# GET /examples/conflict
# HTTP 409

# GET /examples/permission-denied
# HTTP 403


# ==========================================================
# 14. OVERRIDING DEFAULT HTTPException HANDLER
# ==========================================================

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException
):

    # Handles FastAPI HTTPException and
    # Starlette routing errors such as 404 and 405.

    # Preserve custom headers.
    # Some HTTP statuses must not contain a body.

    if (
        100 <= exc.status_code < 200
        or exc.status_code in (204, 205, 304)
    ):

        from fastapi import Response

        return Response(
            status_code=exc.status_code,
            headers=exc.headers
        )

    detail = exc.detail

    message = (
        detail
        if isinstance(detail, str)
        else "Request failed"
    )

    details = (
        detail
        if isinstance(detail, (dict, list))
        else None
    )

    return create_error_response(
        status_code=exc.status_code,
        code=f"HTTP_{exc.status_code}",
        message=message,
        details=details,
        headers=exc.headers
    )


# GET /examples/http-exception
# HTTP 404
# {
#     "success": false,
#     "code": "HTTP_404",
#     "message": "Student not found"
# }

# GET /unknown-route
# HTTP 404 using the same custom format.

# This handler affects the entire application.


# ==========================================================
# 15. REQUEST VALIDATION MODEL
# ==========================================================

class StudentCreate(BaseModel):

    name: str = Field(min_length=2)

    grade: int = Field(ge=1, le=12)


@app.post("/examples/request-validation")
def request_validation(student: StudentCreate):

    # FastAPI validates the request before executing
    # the endpoint function.

    return student


# POST /examples/request-validation
#
# Valid request:
# {"name": "Ali", "grade": 8}
# HTTP 200

# Invalid request:
# {"name": "A", "grade": 20}
# HTTP 422


# ==========================================================
# 16. CUSTOM REQUEST VALIDATION ERROR HANDLER
# ==========================================================

@app.exception_handler(RequestValidationError)
async def request_validation_handler(
    request: Request,
    exc: RequestValidationError
):

    # Convert FastAPI validation errors into
    # a frontend-friendly response structure.

    errors = [
        ErrorDetail(
            field=".".join(
                str(part) for part in error["loc"]
            ),
            message=error["msg"],
            type=error["type"]
        )
        for error in exc.errors()
    ]

    # Avoid exposing raw request bodies or input values.

    return create_error_response(
        status_code=422,
        code="VALIDATION_ERROR",
        message="Request validation failed",
        errors=errors
    )


# POST /examples/request-validation
#
# Request:
# {"name": "A", "grade": 20}
#
# HTTP 422
# {
#     "success": false,
#     "code": "VALIDATION_ERROR",
#     "message": "Request validation failed",
#     "errors": [
#         {
#             "field": "body.name",
#             "message": "String should have at least 2 characters",
#             "type": "string_too_short"
#         },
#         {
#             "field": "body.grade",
#             "message": "Input should be less than or equal to 12",
#             "type": "less_than_equal"
#         }
#     ]
# }


# ==========================================================
# 17. RESPONSE VALIDATION ERROR
# ==========================================================

class StudentResponse(BaseModel):

    id: int

    name: str


@app.get(
    "/examples/response-validation",
    response_model=StudentResponse
)
def response_validation():

    # Intentionally return an invalid response.

    return {
        "id": "invalid",
        "name": "Ali"
    }


# GET /examples/response-validation
# HTTP 500

# Incoming validation failure -> 422
# Outgoing validation failure -> 500


# ==========================================================
# 18. CUSTOM RESPONSE VALIDATION ERROR HANDLER
# ==========================================================

@app.exception_handler(ResponseValidationError)
async def response_validation_handler(
    request: Request,
    exc: ResponseValidationError
):

    # Log limited diagnostic information.
    # Do not expose response data or validation inputs.

    logger.error(
        "Response validation failed: %s errors",
        len(exc.errors())
    )

    return create_error_response(
        status_code=500,
        code="INTERNAL_ERROR",
        message="An unexpected error occurred"
    )


# GET /examples/response-validation
#
# HTTP 500
# {
#     "success": false,
#     "code": "INTERNAL_ERROR",
#     "message": "An unexpected error occurred"
# }


# ==========================================================
# 19. MANUAL PYDANTIC VALIDATION ERROR
# ==========================================================

@app.post("/examples/manual-validation")
def manual_validation(data: dict):

    try:

        # Manually validate incoming dictionary data.

        student = StudentCreate.model_validate(data)

        return student

    except ValidationError as exc:

        errors = [
            ErrorDetail(
                field=".".join(
                    str(part) for part in error["loc"]
                ),
                message=error["msg"],
                type=error["type"]
            )
            for error in exc.errors()
        ]

        return create_error_response(
            status_code=422,
            code="VALIDATION_ERROR",
            message="Invalid student data",
            errors=errors
        )


# POST /examples/manual-validation
#
# Request:
# {"name": "Ali", "grade": 100}
#
# HTTP 422

# Manual ValidationError does not automatically
# become RequestValidationError.

# If invalid data originated internally,
# HTTP 500 may be more appropriate.


# ==========================================================
# 20. EXCEPTION PROPAGATION
# ==========================================================

def student_repository(student_id: int):

    # Simulated database layer.

    return find_student(student_id)


def student_service(student_id: int):

    # Simulated business logic layer.

    return student_repository(student_id)


@app.get("/examples/propagation/{student_id}")
def exception_propagation(student_id: int):

    # Endpoint -> Service -> Repository.
    #
    # If the repository raises an exception,
    # it propagates back to the global handler.

    return student_service(student_id)


# GET /examples/propagation/99
# HTTP 404
#
# No repeated try-except blocks are necessary.


# ==========================================================
# 21. RE-RAISING AN EXCEPTION
# ==========================================================

@app.get("/examples/reraise/{student_id}")
def reraise_exception(student_id: int):

    try:

        return find_student(student_id)

    except StudentNotFoundError:

        logger.info("Student lookup failed")

        # Re-raise the current exception.
        # Preserve its original traceback.

        raise


# GET /examples/reraise/99
# HTTP 404
#
# The global StudentNotFoundError handler executes.


# ==========================================================
# 22. EXCEPTION CHAINING
# ==========================================================

def external_prediction_service():

    # Simulate an upstream service timeout.

    raise TimeoutError("Upstream request timed out")


@app.get("/examples/exception-chaining")
def exception_chaining():

    try:

        return external_prediction_service()

    except TimeoutError as exc:

        # Convert technical exception into
        # an application-specific exception.
        #
        # Preserve original cause using from exc.

        raise UpstreamTimeoutError() from exc


# GET /examples/exception-chaining
#
# HTTP 504
# {
#     "success": false,
#     "code": "UPSTREAM_TIMEOUT",
#     "message": "External service timed out"
# }


# ==========================================================
# 23. INCORRECT BROAD EXCEPTION HANDLING
# ==========================================================

@app.get("/examples/wrong-exception-handling")
def wrong_exception_handling():

    try:

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    except Exception:

        # WRONG:
        # This also catches HTTPException.
        # The intended 404 is converted into 500.

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


# GET /examples/wrong-exception-handling
# HTTP 500
#
# Incorrect because the intended response was 404.


# ==========================================================
# 24. CORRECT EXCEPTION HANDLING
# ==========================================================

@app.get("/examples/correct-exception-handling")
def correct_exception_handling():

    try:

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    except HTTPException:

        # Preserve expected HTTP errors.

        raise

    except Exception:

        logger.error("Unexpected failure")

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


# GET /examples/correct-exception-handling
# HTTP 404
#
# Expected HTTPException is not converted into 500.


# ==========================================================
# 25. GLOBAL FALLBACK EXCEPTION HANDLER
# ==========================================================

@app.exception_handler(Exception)
async def unexpected_exception_handler(
    request: Request,
    exc: Exception
):

    # Final fallback for unexpected application errors.
    #
    # Avoid exposing raw exception messages to clients.

    logger.error(
        "Unexpected application error: %s",
        type(exc).__name__
    )

    return create_error_response(
        status_code=500,
        code="INTERNAL_ERROR",
        message="Something went wrong"
    )


@app.get("/examples/unexpected-error")
def unexpected_error():

    # Intentional unexpected Python exception.

    return {"result": 10 / 0}


# GET /examples/unexpected-error
#
# HTTP 500
# {
#     "success": false,
#     "code": "INTERNAL_ERROR",
#     "message": "Something went wrong"
# }
#
# The ASGI server may still log the exception traceback.


# ==========================================================
# 26. RESOURCE CLEANUP USING FINALLY
# ==========================================================

@app.get("/examples/resource-cleanup")
def resource_cleanup(fail: bool = False):

    # Simulated resource acquisition.

    logger.info("Resource opened")

    try:

        if fail:

            raise RuntimeError("Processing failed")

        return {"message": "Processing successful"}

    finally:

        # Simulated resource cleanup.
        # Real applications should close the actual resource.

        logger.info("Resource closed")


# GET /examples/resource-cleanup
# HTTP 200

# GET /examples/resource-cleanup?fail=true
# HTTP 500
#
# Resource cleanup executes in both cases.


# ==========================================================
# 27. DOCUMENTING ERROR RESPONSES
# ==========================================================

@app.get(
    "/examples/documented/{student_id}",
    response_model=StudentResponse,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Student not found"
        },
        422: {
            "model": ErrorResponse,
            "description": "Request validation failed"
        },
        500: {
            "model": ErrorResponse,
            "description": "Internal server error"
        }
    }
)
def documented_errors(student_id: int):

    return find_student(student_id)


# GET /examples/documented/1
# HTTP 200

# GET /examples/documented/99
# HTTP 404

# GET /examples/documented/abc
# HTTP 422

# Open /docs to see the documented error schemas.
#
# responses={} documents errors but does not
# automatically validate their runtime content.


# ==========================================================
# 28. PRACTICAL AI SERVICE EXCEPTION HANDLING
# ==========================================================

class PredictionRequest(BaseModel):

    text: str = Field(min_length=1)


class PredictionResponse(BaseModel):

    label: str

    confidence: float = Field(ge=0, le=1)


def simulate_prediction(text: str):

    # Simulated model failures.

    if text == "timeout":

        raise TimeoutError("Model timeout")

    if text == "unavailable":

        raise ConnectionError("Model unavailable")

    # Simulated successful prediction.

    return {
        "label": "spam",
        "confidence": 0.95
    }


@app.post(
    "/examples/ai-prediction",
    response_model=PredictionResponse,
    responses={
        502: {"model": ErrorResponse},
        504: {"model": ErrorResponse}
    }
)
def ai_prediction(data: PredictionRequest):

    try:

        return simulate_prediction(data.text)

    except TimeoutError as exc:

        raise UpstreamTimeoutError() from exc

    except ConnectionError as exc:

        raise AppException(
            status_code=502,
            code="UPSTREAM_CONNECTION_ERROR",
            message="Cannot connect to prediction service"
        ) from exc


# POST /examples/ai-prediction
#
# Request:
# {"text": "You have won a prize"}
#
# HTTP 200
# {"label": "spam", "confidence": 0.95}

# Request:
# {"text": "timeout"}
#
# HTTP 504
# {
#     "success": false,
#     "code": "UPSTREAM_TIMEOUT",
#     "message": "External service timed out"
# }

# Request:
# {"text": "unavailable"}
#
# HTTP 502

# No actual AI model or external API is called.


# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. try attempts an operation.

# 2. except handles matching exceptions.

# 3. else executes when try completes normally.

# 4. finally executes during normal exit or
#    exception unwinding.

# 5. raise manually raises an exception.

# 6. Bare raise re-raises the current exception.

# 7. raise NewException(...) from exc preserves
#    the original exception as its cause.

# 8. Catch specific exceptions before general ones.

# 9. HTTPException converts expected failures
#    into HTTP error responses.

# 10. Raise HTTPException instead of returning it.

# 11. HTTPException accepts status_code, detail
#     and optional headers.

# 12. detail can contain JSON-compatible data.

# 13. Custom exceptions inherit Exception.

# 14. @app.exception_handler registers a handler.

# 15. Global handlers reduce duplicated error logic.

# 16. One base exception handler can handle
#     multiple exception subclasses.

# 17. StarletteHTTPException also covers routing errors.

# 18. Preserve important exception headers.

# 19. RequestValidationError normally produces 422.

# 20. ResponseValidationError normally produces 500.

# 21. Manual Pydantic ValidationError must be handled
#     according to the origin of the invalid data.

# 22. Exception handlers can customize response formats.

# 23. A broad except Exception can accidentally
#     catch HTTPException.

# 24. Unexpected errors should return safe messages.

# 25. Never expose internal stack traces or secrets.

# 26. Use logging for debugging and monitoring.

# 27. Use finally or context managers for cleanup.

# 28. Exceptions propagate through the call stack.

# 29. Global handlers do not automatically update
#     OpenAPI response schemas.

# 30. JSONResponse bypasses automatic response
#     model validation.

# 31. Disable debug mode in production.

# 32. Use consistent machine-readable error codes.

# 33. Exception handlers cannot replace an HTTP response
#     after that response has already started.

# 34. Background tasks and streaming operations
#     may require their own error handling.

# 35. Global exception handlers are not a substitute
#     for authentication or authorization.