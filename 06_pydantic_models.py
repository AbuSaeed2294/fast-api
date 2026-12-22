
from fastapi import FastAPI
from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    HttpUrl,
    PositiveInt,
    ConfigDict,
    field_validator,
    model_validator
)
from pydantic.alias_generators import to_camel
from typing import Annotated, Literal
from datetime import datetime, timezone
from uuid import UUID, uuid4

app = FastAPI(title="FastAPI - Pydantic Revision")


# ==========================================================
# 01. BASIC PYDANTIC MODEL
# ==========================================================

class BasicStudent(BaseModel):

    # All fields are required.
    # Pydantic validates their types.

    name: str
    age: int
    grade: int


@app.post("/examples/basic")
def basic_model(student: BasicStudent):

    return student


# POST /examples/basic
#
# Request:
# {"name": "Ali", "age": 14, "grade": 8}
#
# Output:
# {"name": "Ali", "age": 14, "grade": 8}
#
# Missing age or invalid age:
# Output: 422 - Validation Error.



# ==========================================================
# 02. TYPE COERCION
# ==========================================================

class CoercionStudent(BaseModel):

    name: str
    age: int
    active: bool


@app.post("/examples/coercion")
def type_coercion(student: CoercionStudent):

    # Pydantic converts compatible values
    # into the expected Python types.

    return {
        "student": student,
        "age_type": type(student.age).__name__,
        "active_type": type(student.active).__name__
    }


# POST /examples/coercion
#
# Request:
# {"name": "Ali", "age": "14", "active": "true"}
#
# Output:
# {
#     "student": {
#         "name": "Ali",
#         "age": 14,
#         "active": true
#     },
#     "age_type": "int",
#     "active_type": "bool"
# }



# ==========================================================
# 03. REQUIRED, OPTIONAL AND NULLABLE FIELDS
# ==========================================================

class OptionalStudent(BaseModel):

    # Required and non-nullable.
    name: str

    # Required but nullable.
    phone: str | None

    # Omittable and nullable.
    email: str | None = None

    # Omittable with default values.
    grade: int = 8
    active: bool = True


@app.post("/examples/optional")
def optional_fields(student: OptionalStudent):

    return student


# POST /examples/optional
#
# Request:
# {"name": "Ali", "phone": null}
#
# Output:
# {
#     "name": "Ali",
#     "phone": null,
#     "email": null,
#     "grade": 8,
#     "active": true
# }
#
# Request:
# {"name": "Ali"}
#
# Output: 422 - phone is required.



# ==========================================================
# 04. NUMERIC VALIDATION USING FIELD()
# ==========================================================

class NumericStudent(BaseModel):

    name: str

    # ge = greater than or equal to.
    # le = less than or equal to.
    # gt = greater than.
    # lt = less than.

    age: int = Field(ge=5, le=100)
    grade: int = Field(ge=1, le=12)
    marks: float = Field(ge=0, le=100)


@app.post("/examples/numeric-validation")
def numeric_validation(student: NumericStudent):

    return student


# POST /examples/numeric-validation
#
# Request:
# {"name": "Ali", "age": 14, "grade": 8, "marks": 95.5}
#
# Output: Validated student.
#
# grade=20 or age=-5:
# Output: 422 - Validation Error.



# ==========================================================
# 05. STRING LENGTH AND PATTERN VALIDATION
# ==========================================================

class StringStudent(BaseModel):

    # Name must contain 2-50 characters.

    name: str = Field(
        min_length=2,
        max_length=50
    )

    # Code must start with STU followed by 3 digits.

    code: str = Field(
        pattern=r"^STU[0-9]{3}$"
    )


@app.post("/examples/string-validation")
def string_validation(student: StringStudent):

    return student


# POST /examples/string-validation
#
# Request:
# {"name": "Ali", "code": "STU123"}
#
# Output:
# {"name": "Ali", "code": "STU123"}
#
# name="A" or code="ABC123":
# Output: 422 - Validation Error.



# ==========================================================
# 06. ANNOTATED AND REUSABLE VALIDATED TYPES
# ==========================================================

Grade = Annotated[int, Field(ge=1, le=12)]

StudentName = Annotated[
    str,
    Field(min_length=2, max_length=50)
]

Mark = Annotated[int, Field(ge=0, le=100)]


class ReusableStudent(BaseModel):

    # Reuse validation rules across different models.

    name: StudentName
    grade: Grade
    marks: Mark


@app.post("/examples/reusable-types")
def reusable_types(student: ReusableStudent):

    return student


# POST /examples/reusable-types
#
# Request:
# {"name": "Ali", "grade": 8, "marks": 95}
#
# Output: Validated student.
#
# marks=150:
# Output: 422 - Validation Error.



# ==========================================================
# 07. FIELD DEFAULT VALUES AND DOCUMENTATION
# ==========================================================

class DocumentedStudent(BaseModel):

    name: str = Field(
        min_length=2,
        description="Full name of the student",
        examples=["Ali Ahmed"]
    )

    grade: int = Field(
        default=8,
        ge=1,
        le=12,
        description="Current school grade"
    )


@app.post("/examples/documentation")
def field_documentation(student: DocumentedStudent):

    # Field metadata is included in the JSON schema.
    # FastAPI uses it in OpenAPI and Swagger UI.

    return student


# POST /examples/documentation
#
# Request:
# {"name": "Ali"}
#
# Output:
# {"name": "Ali", "grade": 8}
#
# Open /docs to view the documentation.



# ==========================================================
# 08. DEFAULT FACTORY
# ==========================================================

class FactoryStudent(BaseModel):

    # A new UUID is generated for each instance.

    id: UUID = Field(default_factory=uuid4)

    name: str

    # Each instance receives its own list.

    subjects: list[str] = Field(default_factory=list)

    # Generate the current UTC datetime.

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


@app.post("/examples/default-factory")
def default_factory(student: FactoryStudent):

    return student


# POST /examples/default-factory
#
# Request:
# {"name": "Ali"}
#
# Output:
# {
#     "id": "<generated UUID>",
#     "name": "Ali",
#     "subjects": [],
#     "created_at": "<current UTC datetime>"
# }



# ==========================================================
# 09. BUILT-IN VALIDATION TYPES
# ==========================================================

class ContactStudent(BaseModel):

    name: str

    # Validates email format.
    email: EmailStr

    # Validates HTTP or HTTPS URLs.
    website: HttpUrl

    # Must be greater than zero.
    age: PositiveInt


@app.post("/examples/builtin-types")
def builtin_types(student: ContactStudent):

    return student


# POST /examples/builtin-types
#
# Request:
# {
#     "name": "Ali",
#     "email": "ali@example.com",
#     "website": "https://example.com",
#     "age": 14
# }
#
# Output: Validated student.
#
# email="hello" or age=0:
# Output: 422 - Validation Error.
#
# Install email-validator if required.



# ==========================================================
# 10. RESTRICTING VALUES USING LITERAL
# ==========================================================

class StatusStudent(BaseModel):

    name: str

    # Only predefined values are accepted.

    status: Literal[
        "active",
        "inactive",
        "graduated"
    ] = "active"


@app.post("/examples/literal")
def literal_validation(student: StatusStudent):

    return student


# POST /examples/literal
#
# Request:
# {"name": "Ali", "status": "active"}
#
# Output:
# {"name": "Ali", "status": "active"}
#
# status="unknown":
# Output: 422 - Validation Error.



# ==========================================================
# 11. NESTED PYDANTIC MODELS
# ==========================================================

class Address(BaseModel):

    city: str
    country: str


class NestedStudent(BaseModel):

    name: str
    grade: Grade

    # Nested object.
    address: Address


@app.post("/examples/nested")
def nested_model(student: NestedStudent):

    # Access nested fields using dot notation.

    return {
        "student": student,
        "city": student.address.city
    }


# POST /examples/nested
#
# Request:
# {
#     "name": "Ali",
#     "grade": 8,
#     "address": {
#         "city": "Dubai",
#         "country": "UAE"
#     }
# }
#
# Output: Student object and city.
#
# Missing address.country:
# Output: 422 - Validation Error.



# ==========================================================
# 12. LIST OF NESTED MODELS
# ==========================================================

class Subject(BaseModel):

    name: str
    marks: Mark


class SubjectStudent(BaseModel):

    name: str

    # Each item is validated using Subject.
    # At least one subject is required.

    subjects: list[Subject] = Field(min_length=1)


@app.post("/examples/nested-list")
def nested_list(student: SubjectStudent):

    return student


# POST /examples/nested-list
#
# Request:
# {
#     "name": "Ali",
#     "subjects": [
#         {"name": "Math", "marks": 95},
#         {"name": "Science", "marks": 88}
#     ]
# }
#
# Output: Validated student.
#
# Any subject with marks=150:
# Output: 422 - Validation Error.



# ==========================================================
# 13. VALIDATING LIST ITEMS AND LIST LENGTH
# ==========================================================

class MarksStudent(BaseModel):

    # Mark validates every individual item.
    # Field validates the length of the list.

    marks: list[Mark] = Field(
        min_length=1,
        max_length=10
    )


@app.post("/examples/list-validation")
def list_validation(student: MarksStudent):

    return student


# POST /examples/list-validation
#
# Request:
# {"marks": [95, 88, 76]}
#
# Output:
# {"marks": [95, 88, 76]}
#
# {"marks": []}
# Output: 422 - Invalid list length.
#
# {"marks": [95, 150]}
# Output: 422 - Invalid item value.



# ==========================================================
# 14. CUSTOM FIELD VALIDATOR
# ==========================================================

class CustomStudent(BaseModel):

    name: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str):

        # Normalize the name.

        value = value.strip()

        # Apply custom business rules.

        if not value:
            raise ValueError("Name cannot be empty")

        if any(char.isdigit() for char in value):
            raise ValueError("Name cannot contain numbers")

        # Always return the validated value.

        return value


@app.post("/examples/field-validator")
def custom_field_validator(student: CustomStudent):

    return student


# POST /examples/field-validator
#
# Request:
# {"name": "  Ali  "}
#
# Output:
# {"name": "Ali"}
#
# {"name": "Ali123"}
# Output: 422 - Name cannot contain numbers.



# ==========================================================
# 15. FIELD VALIDATOR WITH MODE="BEFORE"
# ==========================================================

class BeforeStudent(BaseModel):

    grade: Grade

    @field_validator("grade", mode="before")
    @classmethod
    def normalize_grade(cls, value):

        # This validator receives the raw input
        # before Pydantic performs type validation.

        if isinstance(value, str):

            value = value.strip()

            if value.startswith("Grade "):

                return value.removeprefix("Grade ")

        return value


@app.post("/examples/before-validator")
def before_validator(student: BeforeStudent):

    return student


# POST /examples/before-validator
#
# Request:
# {"grade": "Grade 8"}
#
# Output:
# {"grade": 8}
#
# Execution:
# "Grade 8" -> "8" -> integer 8.



# ==========================================================
# 16. FIELD VALIDATOR WITH MODE="AFTER"
# ==========================================================

class AfterStudent(BaseModel):

    age: int

    @field_validator("age", mode="after")
    @classmethod
    def validate_age(cls, value: int):

        # Pydantic has already validated the type.
        # value is now an integer.

        if value < 5:
            raise ValueError("Minimum age is 5")

        return value


@app.post("/examples/after-validator")
def after_validator(student: AfterStudent):

    return student


# POST /examples/after-validator
#
# Request:
# {"age": "14"}
#
# Output:
# {"age": 14}
#
# {"age": 3}
# Output: 422 - Minimum age is 5.



# ==========================================================
# 17. MODEL VALIDATOR - CROSS-FIELD VALIDATION
# ==========================================================

class Registration(BaseModel):

    username: str
    password: str = Field(min_length=8)
    confirm_password: str

    @model_validator(mode="after")
    def validate_passwords(self):

        # Compare multiple validated fields.

        if self.password != self.confirm_password:

            raise ValueError(
                "Passwords do not match"
            )

        # Return the validated model instance.

        return self


@app.post("/examples/model-validator")
def custom_model_validator(data: Registration):

    # Never return passwords in the API response.

    return {
        "username": data.username,
        "message": "Validation successful"
    }


# POST /examples/model-validator
#
# Request:
# {
#     "username": "ali",
#     "password": "school123",
#     "confirm_password": "school123"
# }
#
# Output:
# {
#     "username": "ali",
#     "message": "Validation successful"
# }
#
# If passwords do not match:
# Output: 422 - Validation Error.
#
# This example does not create an actual user account.



# ==========================================================
# 18. STRICT VALIDATION FOR AN INDIVIDUAL FIELD
# ==========================================================

class StrictFieldStudent(BaseModel):

    name: str

    # Reject string-to-integer conversion.

    age: int = Field(strict=True)


@app.post("/examples/strict-field")
def strict_field(student: StrictFieldStudent):

    return student


# POST /examples/strict-field
#
# Request:
# {"name": "Ali", "age": 14}
#
# Output: Validated student.
#
# {"name": "Ali", "age": "14"}
# Output: 422 - Expected an integer.



# ==========================================================
# 19. STRICT VALIDATION FOR THE ENTIRE MODEL
# ==========================================================

class StrictStudent(BaseModel):

    model_config = ConfigDict(strict=True)

    name: str
    age: int
    active: bool


@app.post("/examples/strict-model")
def strict_model(student: StrictStudent):

    return student


# POST /examples/strict-model
#
# Request:
# {"name": "Ali", "age": 14, "active": true}
#
# Output: Validated student.
#
# age="14" or active="true":
# Output: 422 - Validation Error.



# ==========================================================
# 20. EXTRA FIELDS - IGNORE
# ==========================================================

class IgnoreStudent(BaseModel):

    # Ignore unknown fields.
    # This is the default Pydantic behavior.

    model_config = ConfigDict(extra="ignore")

    name: str


@app.post("/examples/extra-ignore")
def extra_ignore(student: IgnoreStudent):

    return student


# POST /examples/extra-ignore
#
# Request:
# {"name": "Ali", "unknown": 123}
#
# Output:
# {"name": "Ali"}



# ==========================================================
# 21. EXTRA FIELDS - FORBID
# ==========================================================

class ForbidStudent(BaseModel):

    # Reject unknown fields.

    model_config = ConfigDict(extra="forbid")

    name: str


@app.post("/examples/extra-forbid")
def extra_forbid(student: ForbidStudent):

    return student


# POST /examples/extra-forbid
#
# Request:
# {"name": "Ali", "unknown": 123}
#
# Output: 422 - Extra inputs are not permitted.



# ==========================================================
# 22. EXTRA FIELDS - ALLOW
# ==========================================================

class AllowStudent(BaseModel):

    # Accept and retain unknown fields.

    model_config = ConfigDict(extra="allow")

    name: str


@app.post("/examples/extra-allow")
def extra_allow(student: AllowStudent):

    return student.model_dump()


# POST /examples/extra-allow
#
# Request:
# {"name": "Ali", "unknown": 123}
#
# Output:
# {"name": "Ali", "unknown": 123}



# ==========================================================
# 23. FIELD ALIASES
# ==========================================================

class AliasStudent(BaseModel):

    # External JSON uses camelCase.
    # Python uses snake_case.

    student_name: str = Field(alias="studentName")
    phone_number: str = Field(alias="phoneNumber")


@app.post("/examples/alias")
def field_alias(student: AliasStudent):

    return {
        "python_names": student.model_dump(),
        "json_names": student.model_dump(by_alias=True)
    }


# POST /examples/alias
#
# Request:
# {
#     "studentName": "Ali",
#     "phoneNumber": "0501234567"
# }
#
# Output:
# {
#     "python_names": {
#         "student_name": "Ali",
#         "phone_number": "0501234567"
#     },
#     "json_names": {
#         "studentName": "Ali",
#         "phoneNumber": "0501234567"
#     }
# }



# ==========================================================
# 24. AUTOMATIC ALIAS GENERATION
# ==========================================================

class CamelCaseStudent(BaseModel):

    # Requires Pydantic 2.11 or newer.

    model_config = ConfigDict(
        alias_generator=to_camel,
        validate_by_name=True,
        validate_by_alias=True
    )

    student_name: str
    school_name: str
    phone_number: str


@app.post("/examples/automatic-alias")
def automatic_alias(student: CamelCaseStudent):

    return student.model_dump(by_alias=True)


# POST /examples/automatic-alias
#
# Request:
# {
#     "studentName": "Ali",
#     "schoolName": "ABC School",
#     "phoneNumber": "0501234567"
# }
#
# Output: Same camelCase field names.
#
# snake_case input is also accepted.



# ==========================================================
# 25. MODEL_VALIDATE()
# ==========================================================

class ValidateStudent(BaseModel):

    name: str
    grade: Grade


@app.get("/examples/model-validate")
def model_validate_example():

    # Simulate data received from an external API.

    external_data = {
        "name": "Ali",
        "grade": "8"
    }

    # Validate existing Python data.

    student = ValidateStudent.model_validate(
        external_data
    )

    return {
        "student": student,
        "grade_type": type(student.grade).__name__
    }


# GET /examples/model-validate
#
# Output:
# {
#     "student": {"name": "Ali", "grade": 8},
#     "grade_type": "int"
# }



# ==========================================================
# 26. MODEL_VALIDATE_JSON()
# ==========================================================

@app.get("/examples/model-validate-json")
def validate_json():

    # Validate a JSON string directly.

    json_data = '{"name": "Ali", "grade": 8}'

    student = ValidateStudent.model_validate_json(
        json_data
    )

    return student


# GET /examples/model-validate-json
#
# Output:
# {"name": "Ali", "grade": 8}



# ==========================================================
# 27. MODEL_DUMP() AND MODEL_DUMP_JSON()
# ==========================================================

@app.post("/examples/serialization")
def serialization(student: ValidateStudent):

    # model_dump() returns a Python dictionary.

    python_data = student.model_dump()

    # mode="json" produces JSON-compatible values.

    json_compatible = student.model_dump(mode="json")

    # model_dump_json() returns a JSON string.

    json_string = student.model_dump_json()

    return {
        "dictionary": python_data,
        "json_compatible": json_compatible,
        "json_string": json_string
    }


# POST /examples/serialization
#
# Request:
# {"name": "Ali", "grade": 8}
#
# Output contains:
# - Python dictionary serialized as a JSON object.
# - JSON-compatible dictionary.
# - JSON string.



# ==========================================================
# 28. SERIALIZATION - EXCLUDE OPTIONS
# ==========================================================

class DumpStudent(BaseModel):

    name: str
    grade: int = 8
    email: str | None = None


@app.post("/examples/dump-options")
def dump_options(student: DumpStudent):

    return {

        # All model fields.

        "all_fields": student.model_dump(),

        # Only explicitly provided fields.

        "exclude_unset": student.model_dump(
            exclude_unset=True
        ),

        # Exclude fields containing None.

        "exclude_none": student.model_dump(
            exclude_none=True
        ),

        # Exclude values equal to defaults.

        "exclude_defaults": student.model_dump(
            exclude_defaults=True
        )
    }


# POST /examples/dump-options
#
# Request:
# {"name": "Ali", "grade": 8}
#
# Output:
# {
#     "all_fields": {
#         "name": "Ali",
#         "grade": 8,
#         "email": null
#     },
#     "exclude_unset": {
#         "name": "Ali",
#         "grade": 8
#     },
#     "exclude_none": {
#         "name": "Ali",
#         "grade": 8
#     },
#     "exclude_defaults": {
#         "name": "Ali"
#     }
# }



# ==========================================================
# 29. SERIALIZATION - INCLUDE AND EXCLUDE
# ==========================================================

@app.post("/examples/include-exclude")
def include_exclude(student: DumpStudent):

    return {

        "included": student.model_dump(
            include={"name"}
        ),

        "excluded": student.model_dump(
            exclude={"email"}
        )
    }


# POST /examples/include-exclude
#
# Request:
# {"name": "Ali", "grade": 8}
#
# Output:
# {
#     "included": {"name": "Ali"},
#     "excluded": {"name": "Ali", "grade": 8}
# }



# ==========================================================
# 30. MODEL_COPY()
# ==========================================================

@app.post("/examples/model-copy")
def copy_model(student: ValidateStudent):

    # Create a new model without modifying the original.

    updated = student.model_copy(
        update={"grade": 9}
    )

    return {
        "original": student,
        "updated": updated
    }


# POST /examples/model-copy
#
# Request:
# {"name": "Ali", "grade": 8}
#
# Output:
# {
#     "original": {"name": "Ali", "grade": 8},
#     "updated": {"name": "Ali", "grade": 9}
# }
#
# IMPORTANT:
# model_copy(update=...) does not validate updates.
#
# To validate merged data, use:
#
# ValidateStudent.model_validate({
#     **student.model_dump(),
#     "grade": 9
# })



# ==========================================================
# 31. VALIDATING DEFAULT VALUES
# ==========================================================

class ValidatedDefaultStudent(BaseModel):

    # Default values are not normally validated.
    # validate_default=True enables their validation.

    grade: Grade = Field(
        default=8,
        validate_default=True
    )


@app.post("/examples/validate-default")
def validate_default(student: ValidatedDefaultStudent):

    return student


# POST /examples/validate-default
#
# Request:
# {}
#
# Output:
# {"grade": 8}
#
# If the declared default were 20,
# model creation with an omitted grade would fail.



# ==========================================================
# 32. VALIDATION ON ATTRIBUTE ASSIGNMENT
# ==========================================================

class AssignmentStudent(BaseModel):

    # Validate when existing attributes are changed.

    model_config = ConfigDict(
        validate_assignment=True
    )

    name: str
    grade: Grade


@app.post("/examples/assignment")
def assignment_validation(student: AssignmentStudent):

    student.grade = 9

    return student


# POST /examples/assignment
#
# Request:
# {"name": "Ali", "grade": 8}
#
# Output:
# {"name": "Ali", "grade": 9}
#
# student.grade = 20
# would raise a Pydantic ValidationError.
#
# Assignment validation is disabled by default.



# ==========================================================
# 33. MODEL INHERITANCE AND SEPARATE SCHEMAS
# ==========================================================

class StudentBase(BaseModel):

    name: StudentName
    email: EmailStr


class StudentCreate(StudentBase):

    # Inherits name and email.

    password: str = Field(min_length=8)


class StudentUpdate(BaseModel):

    # Separate partial update schema.

    name: StudentName | None = None
    email: EmailStr | None = None


class StudentResponse(StudentBase):

    # Public response schema.
    # Password is deliberately not included.

    id: int


@app.post(
    "/examples/inheritance",
    response_model=StudentResponse,
    status_code=201
)
def create_student(student: StudentCreate):

    # Educational example only.
    # No actual account is created or persisted.

    return StudentResponse(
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
# Output: HTTP 201
# {
#     "id": 1,
#     "name": "Ali",
#     "email": "ali@example.com"
# }
#
# Password is not included in the public response.



# ==========================================================
# 34. FROM_ATTRIBUTES - ORM STYLE OBJECTS
# ==========================================================

class DatabaseStudent:

    # Simulate an object returned by an ORM.

    def __init__(self, id, name):

        self.id = id
        self.name = name


class ORMStudent(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    name: str


@app.get("/examples/from-attributes")
def from_attributes():

    db_student = DatabaseStudent(
        id=1,
        name="Ali"
    )

    # Read values from object attributes
    # instead of requiring a dictionary.

    student = ORMStudent.model_validate(
        db_student
    )

    return student


# GET /examples/from-attributes
#
# Output:
# {"id": 1, "name": "Ali"}



# ==========================================================
# 35. GENERATING JSON SCHEMA
# ==========================================================

@app.get("/examples/json-schema")
def json_schema():

    # Generate a JSON schema from a Pydantic model.
    # FastAPI uses model schemas for OpenAPI.
    # JSON schemas are also useful for structured
    # LLM outputs and external integrations.

    return ValidateStudent.model_json_schema()


# GET /examples/json-schema
#
# Output:
# JSON schema describing the Student model,
# including its properties and validation constraints.



# ==========================================================
# 36. PRACTICAL AI / ML INPUT VALIDATION
# ==========================================================

FeatureValue = Annotated[
    float,
    Field(allow_inf_nan=False)
]


class PredictionInput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    # Validate the expected feature vector length.
    # Every feature must be a finite numeric value.

    features: list[FeatureValue] = Field(
        min_length=4,
        max_length=4
    )

    model_version: Literal["v1", "v2"] = "v1"


@app.post("/examples/prediction-input")
def prediction_input(data: PredictionInput):

    # Validate input before sending it to an ML model.
    # No actual prediction model is executed here.

    return {
        "message": "Prediction input validated",
        "features": data.features,
        "model_version": data.model_version
    }


# POST /examples/prediction-input
#
# Request:
# {
#     "features": [5.1, 3.5, 1.4, 0.2],
#     "model_version": "v1"
# }
#
# Output:
# {
#     "message": "Prediction input validated",
#     "features": [5.1, 3.5, 1.4, 0.2],
#     "model_version": "v1"
# }
#
# If the feature vector contains only 2 values:
# Output: 422 - Invalid feature length.



# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. Pydantic is a data validation and serialization
#    library based on Python type annotations.

# 2. Pydantic can be used independently of FastAPI.

# 3. Python type hints alone do not enforce types
#    at runtime.

# 4. BaseModel provides validation, parsing,
#    serialization and schema generation.

# 5. Pydantic performs compatible type conversions
#    by default. This is called type coercion.

# 6. Strict mode disables many automatic conversions.

# 7. A nullable field is not necessarily omittable.

# 8. Field() defines validation rules and metadata.

# 9. Annotated allows reusable validated types.

# 10. default_factory generates default values
#     when a new model instance needs them.

# 11. Nested models are validated recursively.

# 12. Lists can contain validated model instances.

# 13. field_validator validates individual fields.

# 14. mode="before" receives raw input.

# 15. mode="after" receives parsed values.

# 16. model_validator validates model-level rules
#     and relationships between multiple fields.

# 17. ConfigDict configures model behavior.

# 18. Extra fields are ignored by default.

# 19. extra="forbid" rejects unknown fields.

# 20. extra="allow" retains unknown fields.

# 21. Aliases map external names to Python fields.

# 22. model_validate() validates Python data.

# 23. model_validate_json() validates JSON text.

# 24. model_dump() returns a Python dictionary.

# 25. model_dump_json() returns a JSON string.

# 26. exclude_unset removes fields not supplied.

# 27. exclude_none removes fields containing None.

# 28. exclude_defaults removes values equal to defaults.

# 29. model_copy(update=...) does not validate updates.

# 30. Default values are not validated by default.

# 31. validate_assignment=True enables validation
#     when existing model attributes are changed.

# 32. Separate create, update and response schemas.

# 33. from_attributes=True supports attribute-based
#     objects such as ORM records.

# 34. model_json_schema() generates JSON schema.

# 35. Standalone Pydantic raises ValidationError.
#     FastAPI normally converts request validation
#     errors into HTTP 422 responses.

# 36. Pydantic v2 uses the Rust-based pydantic-core.

# 37. Pydantic validation does not replace database
#     constraints, authentication or authorization.
