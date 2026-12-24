
from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Annotated, Generic, TypeVar, Literal, Any

app = FastAPI(title="FastAPI - Response Models Revision")


# ==========================================================
# SAMPLE DATA AND SHARED MODELS
# ==========================================================

student_data = {
    "id": 1,
    "name": "Ali",
    "grade": 8,
    "email": "ali@example.com",
    "password_hash": "example_hash",
    "internal_notes": "Confidential"
}


class StudentResponse(BaseModel):

    id: int
    name: str
    grade: int
    email: EmailStr


class StudentSummary(BaseModel):

    id: int
    name: str



# ==========================================================
# 01. WITHOUT RESPONSE MODEL
# ==========================================================

@app.get("/examples/without-model")
def without_response_model():

    # Returns the entire dictionary.
    # No response schema filters the fields.
    # Demonstrates why public response models are useful.

    return student_data


# GET /examples/without-model
#
# Output:
# All fields, including password_hash and internal_notes.
#
# WARNING:
# Never expose confidential fields in a production API.



# ==========================================================
# 02. BASIC RESPONSE MODEL
# ==========================================================

@app.get(
    "/examples/basic",
    response_model=StudentResponse
)
def basic_response():

    # FastAPI validates the outgoing data.
    # Fields not declared in StudentResponse are removed.

    return student_data


# GET /examples/basic
#
# Output:
# {
#     "id": 1,
#     "name": "Ali",
#     "grade": 8,
#     "email": "ali@example.com"
# }



# ==========================================================
# 03. RESPONSE MODEL USING RETURN TYPE ANNOTATION
# ==========================================================

@app.get("/examples/return-type")
def return_type() -> StudentSummary:

    # FastAPI infers the response model
    # from the return type annotation.

    return StudentSummary(
        id=1,
        name="Ali"
    )


# GET /examples/return-type
#
# Output:
# {"id": 1, "name": "Ali"}



# ==========================================================
# 04. RESPONSE_MODEL AND RETURN ANNOTATION TOGETHER
# ==========================================================

@app.get(
    "/examples/response-priority",
    response_model=StudentSummary
)
def response_priority() -> Any:

    # Explicit response_model takes priority
    # over the return type annotation.

    return student_data


# GET /examples/response-priority
#
# Output:
# {"id": 1, "name": "Ali"}



# ==========================================================
# 05. SEPARATE REQUEST AND RESPONSE MODELS
# ==========================================================

class StudentCreate(BaseModel):

    name: str
    email: EmailStr
    password: str = Field(min_length=8)


class StudentCreated(BaseModel):

    id: int
    name: str
    email: EmailStr


@app.post(
    "/examples/separate-models",
    response_model=StudentCreated,
    status_code=201
)
def create_student(student: StudentCreate):

    # StudentCreate validates incoming data.
    # StudentCreated defines outgoing data.
    # Never return passwords to the client.
    # This example does not persist an actual account.

    return {
        "id": 1,
        "name": student.name,
        "email": student.email
    }


# POST /examples/separate-models
#
# Request:
# {
#     "name": "Ali",
#     "email": "ali@example.com",
#     "password": "school123"
# }
#
# Output: HTTP 201
# {
#     "id": 1,
#     "name": "Ali",
#     "email": "ali@example.com"
# }



# ==========================================================
# 06. RESPONSE MODEL INHERITANCE
# ==========================================================

class StudentBase(BaseModel):

    name: str
    email: EmailStr


class CreateStudent(StudentBase):

    password: str = Field(min_length=8)


class PublicStudent(StudentBase):

    id: int


@app.post(
    "/examples/inheritance",
    response_model=PublicStudent,
    status_code=201
)
def inheritance(student: CreateStudent):

    # Common fields are inherited from StudentBase.
    # CreateStudent contains input-only fields.
    # PublicStudent contains public output fields.

    return PublicStudent(
        id=1,
        name=student.name,
        email=student.email
    )


# POST /examples/inheritance
#
# Request:
# {
#     "name": "Ali",
#     "email": "ali@example.com",
#     "password": "school123"
# }
#
# Output:
# {
#     "name": "Ali",
#     "email": "ali@example.com",
#     "id": 1
# }



# ==========================================================
# 07. LIST OF RESPONSE MODELS
# ==========================================================

students = [
    {"id": 1, "name": "Ali", "grade": 8},
    {"id": 2, "name": "Sara", "grade": 7},
    {"id": 3, "name": "Ahmed", "grade": 8},
    {"id": 4, "name": "Mary", "grade": 9}
]


@app.get(
    "/examples/list",
    response_model=list[StudentSummary]
)
def list_response():

    # Every item in the list is validated.
    # Undeclared fields are removed from every item.

    return students


# GET /examples/list
#
# Output:
# [
#     {"id": 1, "name": "Ali"},
#     {"id": 2, "name": "Sara"},
#     {"id": 3, "name": "Ahmed"},
#     {"id": 4, "name": "Mary"}
# ]



# ==========================================================
# 08. NESTED RESPONSE MODELS
# ==========================================================

class AddressResponse(BaseModel):

    city: str
    country: str


class StudentWithAddress(BaseModel):

    id: int
    name: str
    address: AddressResponse


@app.get(
    "/examples/nested",
    response_model=StudentWithAddress
)
def nested_response():

    # Nested models are also validated and filtered.

    return {
        "id": 1,
        "name": "Ali",
        "address": {
            "city": "Dubai",
            "country": "UAE",
            "internal_code": "PRIVATE"
        }
    }


# GET /examples/nested
#
# Output:
# {
#     "id": 1,
#     "name": "Ali",
#     "address": {
#         "city": "Dubai",
#         "country": "UAE"
#     }
# }



# ==========================================================
# 09. OPTIONAL RESPONSE MODEL
# ==========================================================

@app.get(
    "/examples/optional",
    response_model=StudentSummary | None
)
def optional_response(found: bool = True):

    # Response can contain either a StudentSummary
    # object or JSON null.

    if not found:
        return None

    return student_data


# GET /examples/optional
# Output: {"id": 1, "name": "Ali"}
#
# GET /examples/optional?found=false
# Output: null
#
# HTTP status is 200 in both cases.
#
# For missing resources, 404 is generally preferable.



# ==========================================================
# 10. RESPONSE_MODEL_INCLUDE
# ==========================================================

@app.get(
    "/examples/include",
    response_model=StudentResponse,
    response_model_include={"id", "name"}
)
def include_fields():

    # Return only the specified fields.
    # The full response model is still used for validation.

    return student_data


# GET /examples/include
#
# Output:
# {"id": 1, "name": "Ali"}
#
# OpenAPI still documents the full StudentResponse schema.



# ==========================================================
# 11. RESPONSE_MODEL_EXCLUDE
# ==========================================================

@app.get(
    "/examples/exclude",
    response_model=StudentResponse,
    response_model_exclude={"email"}
)
def exclude_fields():

    # Exclude the specified fields from serialization.

    return student_data


# GET /examples/exclude
#
# Output:
# {
#     "id": 1,
#     "name": "Ali",
#     "grade": 8
# }
#
# Prefer dedicated public response models
# for different API contracts.



# ==========================================================
# SHARED MODEL FOR SERIALIZATION OPTIONS
# ==========================================================

class StudentDefaults(BaseModel):

    name: str
    grade: int = 8
    email: str | None = None
    active: bool = True



# ==========================================================
# 12. RESPONSE_MODEL_EXCLUDE_UNSET
# ==========================================================

@app.get(
    "/examples/exclude-unset",
    response_model=StudentDefaults,
    response_model_exclude_unset=True
)
def exclude_unset():

    # Exclude fields not explicitly provided.
    # Explicit default values are still included.

    return {
        "name": "Ali",
        "grade": 8
    }


# GET /examples/exclude-unset
#
# Output:
# {"name": "Ali", "grade": 8}



# ==========================================================
# 13. RESPONSE_MODEL_EXCLUDE_NONE
# ==========================================================

@app.get(
    "/examples/exclude-none",
    response_model=StudentDefaults,
    response_model_exclude_none=True
)
def exclude_none():

    # Remove fields whose value is None.
    # Other default values remain included.

    return {
        "name": "Ali",
        "email": None
    }


# GET /examples/exclude-none
#
# Output:
# {
#     "name": "Ali",
#     "grade": 8,
#     "active": true
# }



# ==========================================================
# 14. RESPONSE_MODEL_EXCLUDE_DEFAULTS
# ==========================================================

@app.get(
    "/examples/exclude-defaults",
    response_model=StudentDefaults,
    response_model_exclude_defaults=True
)
def exclude_defaults():

    # Exclude fields whose values equal their defaults.
    # Even explicitly provided default values are excluded.

    return {
        "name": "Ali",
        "grade": 8
    }


# GET /examples/exclude-defaults
#
# Output:
# {"name": "Ali"}



# ==========================================================
# 15. COMBINING RESPONSE FILTERING OPTIONS
# ==========================================================

@app.get(
    "/examples/combined-options",
    response_model=StudentDefaults,
    response_model_exclude_unset=True,
    response_model_exclude_none=True
)
def combined_options():

    # Exclude omitted fields and None values.

    return {
        "name": "Ali",
        "email": None,
        "grade": 9
    }


# GET /examples/combined-options
#
# Output:
# {"name": "Ali", "grade": 9}



# ==========================================================
# 16. RESPONSE MODEL ALIASES
# ==========================================================

class AliasStudent(BaseModel):

    student_name: str = Field(
        serialization_alias="studentName"
    )

    phone_number: str = Field(
        serialization_alias="phoneNumber"
    )


@app.get(
    "/examples/alias",
    response_model=AliasStudent
)
def response_alias():

    # FastAPI serializes using aliases by default.
    # Useful for camelCase frontend API contracts.

    return {
        "student_name": "Ali",
        "phone_number": "0501234567"
    }


# GET /examples/alias
#
# Output:
# {
#     "studentName": "Ali",
#     "phoneNumber": "0501234567"
# }



# ==========================================================
# 17. DISABLING RESPONSE MODEL ALIASES
# ==========================================================

@app.get(
    "/examples/no-alias",
    response_model=AliasStudent,
    response_model_by_alias=False
)
def disable_alias():

    # Return original Python field names.

    return {
        "student_name": "Ali",
        "phone_number": "0501234567"
    }


# GET /examples/no-alias
#
# Output:
# {
#     "student_name": "Ali",
#     "phone_number": "0501234567"
# }



# ==========================================================
# 18. UNION RESPONSE MODELS
# ==========================================================

class StudentUser(BaseModel):

    role: Literal["student"]
    name: str
    grade: int


class TeacherUser(BaseModel):

    role: Literal["teacher"]
    name: str
    subject: str


@app.get(
    "/examples/union/{role}",
    response_model=StudentUser | TeacherUser
)
def union_response(
    role: Literal["student", "teacher"]
):

    # Response can match either schema.

    if role == "student":

        return {
            "role": "student",
            "name": "Ali",
            "grade": 8
        }

    return {
        "role": "teacher",
        "name": "Ahmed",
        "subject": "Math"
    }


# GET /examples/union/student
#
# Output:
# {"role": "student", "name": "Ali", "grade": 8}
#
# GET /examples/union/teacher
#
# Output:
# {"role": "teacher", "name": "Ahmed", "subject": "Math"}



# ==========================================================
# 19. DISCRIMINATED UNION RESPONSE
# ==========================================================

UserResponse = Annotated[
    StudentUser | TeacherUser,
    Field(discriminator="role")
]


@app.get(
    "/examples/discriminated-union",
    response_model=UserResponse
)
def discriminated_union():

    # Pydantic uses role to select the correct schema.
    # The discriminator must identify a valid variant.

    return {
        "role": "teacher",
        "name": "Ahmed",
        "subject": "Math"
    }


# GET /examples/discriminated-union
#
# Output:
# {"role": "teacher", "name": "Ahmed", "subject": "Math"}



# ==========================================================
# 20. GENERIC API RESPONSE MODEL
# ==========================================================

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):

    success: bool = True
    message: str
    data: T


@app.get(
    "/examples/generic",
    response_model=ApiResponse[StudentSummary]
)
def generic_response():

    # T becomes StudentSummary.
    # The data field is validated using StudentSummary.

    return {
        "message": "Student retrieved",
        "data": student_data
    }


# GET /examples/generic
#
# Output:
# {
#     "success": true,
#     "message": "Student retrieved",
#     "data": {
#         "id": 1,
#         "name": "Ali"
#     }
# }



# ==========================================================
# 21. GENERIC RESPONSE WITH A LIST
# ==========================================================

@app.get(
    "/examples/generic-list",
    response_model=ApiResponse[list[StudentSummary]]
)
def generic_list_response():

    # T becomes list[StudentSummary].
    # Every student inside data is validated.

    return {
        "message": "Students retrieved",
        "data": students
    }


# GET /examples/generic-list
#
# Output:
# {
#     "success": true,
#     "message": "Students retrieved",
#     "data": [
#         {"id": 1, "name": "Ali"},
#         {"id": 2, "name": "Sara"},
#         {"id": 3, "name": "Ahmed"},
#         {"id": 4, "name": "Mary"}
#     ]
# }



# ==========================================================
# 22. GENERIC PAGINATION RESPONSE
# ==========================================================

class PaginatedResponse(BaseModel, Generic[T]):

    total: int
    skip: int
    limit: int
    items: list[T]


@app.get(
    "/examples/pagination",
    response_model=PaginatedResponse[StudentSummary]
)
def paginated_response(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10
):

    # total represents the complete record count.
    # items contains only the requested page.

    return {
        "total": len(students),
        "skip": skip,
        "limit": limit,
        "items": students[skip:skip + limit]
    }


# GET /examples/pagination?skip=0&limit=2
#
# Output:
# {
#     "total": 4,
#     "skip": 0,
#     "limit": 2,
#     "items": [
#         {"id": 1, "name": "Ali"},
#         {"id": 2, "name": "Sara"}
#     ]
# }
#
# In production, perform pagination in the database.



# ==========================================================
# 23. RESPONSE VALIDATION ERROR - INVALID TYPE
# ==========================================================

@app.get(
    "/examples/invalid-type",
    response_model=StudentSummary
)
def invalid_response_type():

    # id must be an integer.
    # "hello" cannot be converted into an integer.

    return {
        "id": "hello",
        "name": "Ali"
    }


# GET /examples/invalid-type
#
# Output: HTTP 500 Internal Server Error.
#
# FastAPI raises ResponseValidationError.
# This is an intentional failure demonstration.



# ==========================================================
# 24. RESPONSE VALIDATION ERROR - MISSING FIELD
# ==========================================================

@app.get(
    "/examples/missing-field",
    response_model=StudentSummary
)
def missing_response_field():

    # name is required by StudentSummary.

    return {
        "id": 1
    }


# GET /examples/missing-field
#
# Output: HTTP 500 Internal Server Error.
#
# Request validation error  -> 422
# Response validation error -> 500



# ==========================================================
# 25. RESPONSE TYPE COERCION
# ==========================================================

@app.get(
    "/examples/coercion",
    response_model=StudentSummary
)
def response_coercion():

    # Pydantic converts compatible values.
    # String "1" becomes integer 1.

    return {
        "id": "1",
        "name": "Ali"
    }


# GET /examples/coercion
#
# Output:
# {"id": 1, "name": "Ali"}



# ==========================================================
# 26. STRICT RESPONSE VALIDATION
# ==========================================================

class StrictStudentResponse(BaseModel):

    model_config = ConfigDict(strict=True)

    id: int
    name: str


@app.get(
    "/examples/strict",
    response_model=StrictStudentResponse
)
def strict_response():

    # Strict validation rejects string-to-int conversion.

    return {
        "id": "1",
        "name": "Ali"
    }


# GET /examples/strict
#
# Output: HTTP 500 Internal Server Error.
#
# Intentional failure demonstration.



# ==========================================================
# 27. DOCUMENTING ADDITIONAL ERROR RESPONSES
# ==========================================================

class ErrorResponse(BaseModel):

    detail: str


@app.get(
    "/examples/students/{student_id}",
    response_model=StudentSummary,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Student not found"
        }
    }
)
def additional_responses(student_id: int):

    # Document possible error responses in OpenAPI.
    # The responses parameter does not enforce
    # runtime validation of the error response.

    for student in students:

        if student["id"] == student_id:
            return student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# GET /examples/students/1
#
# Output: HTTP 200
# {"id": 1, "name": "Ali"}
#
# GET /examples/students/99
#
# Output: HTTP 404
# {"detail": "Student not found"}



# ==========================================================
# 28. RESPONSE_MODEL=NONE
# ==========================================================

@app.get(
    "/examples/no-response-model",
    response_model=None
)
def disable_response_model() -> Response | dict:

    # Disable automatic response-model generation.
    # Useful for return annotations containing
    # types that cannot form a Pydantic schema.

    return {
        "message": "No response model"
    }


# GET /examples/no-response-model
#
# Output:
# {"message": "No response model"}



# ==========================================================
# 29. RETURNING JSONRESPONSE DIRECTLY
# ==========================================================

@app.get("/examples/json-response")
def direct_json_response():

    # Returning a Response directly bypasses
    # automatic response model validation and filtering.

    return JSONResponse(
        status_code=200,
        content={
            "message": "Custom response"
        },
        headers={
            "X-Custom-Header": "Example"
        }
    )


# GET /examples/json-response
#
# Output:
# {"message": "Custom response"}
#
# Response header:
# X-Custom-Header: Example
#
# Never pass confidential database records directly
# into JSONResponse without filtering them first.



# ==========================================================
# 30. REDIRECT RESPONSE
# ==========================================================

@app.get(
    "/examples/redirect",
    response_model=None
)
def redirect_response():

    # Return a redirect instead of JSON.

    return RedirectResponse(
        url="/docs",
        status_code=307
    )


# GET /examples/redirect
#
# Output: HTTP 307 Temporary Redirect.
# Browser navigates to /docs.



# ==========================================================
# 31. ORM OBJECT RESPONSE
# ==========================================================

class DatabaseStudent:

    # Simulate an object returned by SQLAlchemy.

    def __init__(self, id, name, password_hash):

        self.id = id
        self.name = name
        self.password_hash = password_hash


class ORMStudentResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    name: str


@app.get(
    "/examples/orm",
    response_model=ORMStudentResponse
)
def orm_response():

    # Read fields from object attributes.
    # Return only public response fields.

    return DatabaseStudent(
        id=1,
        name="Ali",
        password_hash="example_hash"
    )


# GET /examples/orm
#
# Output:
# {"id": 1, "name": "Ali"}



# ==========================================================
# 32. PRACTICAL AI / ML RESPONSE MODEL
# ==========================================================

class PredictionRequest(BaseModel):

    text: str = Field(min_length=1)


class PredictionResponse(BaseModel):

    label: Literal["spam", "not_spam"]

    confidence: float = Field(
        ge=0,
        le=1
    )

    model_version: str


@app.post(
    "/examples/predict",
    response_model=PredictionResponse
)
def predict(data: PredictionRequest):

    # Request model validates incoming text.
    # Response model validates prediction output.
    # Internal fields are filtered from the response.
    #
    # This is a simulated prediction.
    # No actual ML model is executed.

    return {
        "label": "spam",
        "confidence": 0.96,
        "model_version": "v1",
        "internal_model_path": "/models/spam.pkl"
    }


# POST /examples/predict
#
# Request:
# {"text": "You have won a prize"}
#
# Output:
# {
#     "label": "spam",
#     "confidence": 0.96,
#     "model_version": "v1"
# }
#
# If confidence is greater than 1,
# response validation fails with HTTP 500.



# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. Response models define the outgoing API contract.

# 2. They validate, filter, serialize and document data.

# 3. response_model=Model explicitly declares the schema.

# 4. Return type annotations can also define the schema.

# 5. Explicit response_model takes priority.

# 6. Separate request and response models.

# 7. Never expose passwords or password hashes.

# 8. list[Model] validates every item in a response list.

# 9. Nested response models validate nested objects.

# 10. Model | None permits a JSON null response.

# 11. response_model_include selects specified fields.

# 12. response_model_exclude removes specified fields.

# 13. Include and exclude options do not change
#     the full OpenAPI response model schema.

# 14. exclude_unset removes fields not explicitly set.

# 15. exclude_none removes fields containing None.

# 16. exclude_defaults removes values equal to defaults.

# 17. response_model_by_alias controls output aliases.

# 18. Union models support multiple response structures.

# 19. Discriminated unions select a schema using a field.

# 20. Generic models provide reusable typed structures.

# 21. Pagination responses commonly contain items,
#     total, skip and limit.

# 22. Invalid request data normally returns HTTP 422.

# 23. Invalid response data normally returns HTTP 500.

# 24. Response validation may perform type coercion.

# 25. Strict mode prevents many automatic conversions.

# 26. responses={} documents additional HTTP responses.

# 27. responses={} does not enforce runtime validation
#     of those additional responses.

# 28. response_model=None disables automatic
#     response-model generation and validation.

# 29. Returning Response or JSONResponse directly
#     bypasses automatic response model filtering.

# 30. from_attributes=True supports attribute-based
#     model validation, including ORM objects.

# 31. Response models do not provide authorization.

# 32. Response models are useful for validating
#     AI/ML prediction output structures.