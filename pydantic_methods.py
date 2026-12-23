from pydantic import BaseModel, Field, ConfigDict, ValidationError, TypeAdapter
from datetime import datetime

class Student(BaseModel):
    name: str
    age: int = Field(ge=5, le=100)
    grade: int = Field(default=8, ge=1, le=12)
    email: str | None = None
    active: bool = True

student = Student(name="Ali", age=14)

# ==========================================
# 1. SERIALIZATION — DATA GOING OUT
# ==========================================

# 01. I want to convert a model into a dictionary.
student.model_dump()
# {"name": "Ali", "age": 14, "grade": 8,
#  "email": None, "active": True}

# 02. I want to convert a model into a JSON string.
student.model_dump_json()
# '{"name":"Ali","age":14,"grade":8,
#   "email":null,"active":true}'

# 03. I want JSON-compatible values in a dictionary.
class Event(BaseModel):
    created_at: datetime
event = Event(created_at=datetime(2026, 12, 23))
event.model_dump(mode="json")
# {"created_at": "2026-12-23T00:00:00"}

# 04. I only want fields provided by the client.
# Most useful for PATCH APIs.
student.model_dump(exclude_unset=True)
# {"name": "Ali", "age": 14}
# Explicitly provided None values are retained.

# 05. I want to remove all None values.
student.model_dump(exclude_none=True)
# {"name": "Ali", "age": 14, "grade": 8,
#  "active": True}

# 06. I want to remove values equal to their defaults.
student.model_dump(exclude_defaults=True)
# {"name": "Ali", "age": 14}
# Even explicitly provided defaults are removed.

# 07. I only want specific fields.
student.model_dump(include={"name", "age"})
# {"name": "Ali", "age": 14}

# 08. I want to remove specific fields.
student.model_dump(exclude={"email", "active"})
# {"name": "Ali", "age": 14, "grade": 8}
# Prefer dedicated response models for sensitive data.

# 09. I want camelCase keys for my React frontend.
class User(BaseModel):
    first_name: str = Field(alias="firstName")
    last_name: str = Field(alias="lastName")

user = User(firstName="Ali", lastName="Ahmed")
user.model_dump()
# {"first_name": "Ali", "last_name": "Ahmed"}
user.model_dump(by_alias=True)
# {"firstName": "Ali", "lastName": "Ahmed"}

# 10. I want to combine multiple serialization rules.
student.model_dump(
    exclude_none=True, exclude_unset=True
)
# {"name": "Ali", "age": 14}

# ==========================================
# 2. VALIDATION — DATA COMING IN
# ==========================================

# 11. I received a dictionary and want to validate it.
data = {"name": "Ali", "age": "14"}
s = Student.model_validate(data)
# s.age = 14 (int, not str)
# Compatible values are converted automatically.

# 12. I don't want automatic type conversion.
try:
    Student.model_validate(data, strict=True)
except ValidationError as e:
    print(e)
# ValidationError: age must be an integer.

# 13. I received a JSON string and want to validate it.
# Useful for external APIs and LLM responses.
data = '{"name": "Ali", "age": 14}'
s = Student.model_validate_json(data)
# s.name = "Ali", s.age = 14
# No need for json.loads().

# 14. All my input values are strings.
# Useful for forms, CSV and environment variables.
data = {
    "name": "Ali", "age": "14",
    "grade": "8", "active": "true"
}
s = Student.model_validate_strings(data)
# s.age = 14, s.grade = 8, s.active = True

# 24. I want to validate a database/ORM object.
class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str

class DatabaseStudent:
    def __init__(self, id, name):
        self.id = id
        self.name = name

db_student = DatabaseStudent(1, "Ali")
s = StudentResponse.model_validate(db_student)
s.model_dump()
# {"id": 1, "name": "Ali"}

# ==========================================
# 3. COPYING — DUPLICATE OR UPDATE DATA
# ==========================================

# 15. I want a copy of an existing model.
copied = student.model_copy()
# copied is student -> False
# Nested objects may still be shared.

# 16. I want to update without changing the original.
updated = student.model_copy(update={"grade": 9})
# student.grade = 8
# updated.grade = 9
# WARNING: Updated values are NOT validated.
invalid = student.model_copy(update={"grade": 100})
# invalid.grade = 100 (no validation error)

# 17. I want to update AND validate the new values.
updated = Student.model_validate({
    **student.model_dump(), "grade": 9
})
# updated.grade = 9
# grade=100 would raise ValidationError.

# 18. I want an independent copy of nested objects.
class SchoolStudent(BaseModel):
    name: str
    subjects: list[str]

original = SchoolStudent(name="Ali", subjects=["Math"])
shallow = original.model_copy()
shallow.subjects.append("Science")
# original.subjects = ["Math", "Science"]

deep = original.model_copy(deep=True)
deep.subjects.append("English")
# original.subjects = ["Math", "Science"]
# deep.subjects = ["Math", "Science", "English"]

# ==========================================
# 4. CONSTRUCTION — CREATE OR REBUILD MODELS
# ==========================================

# 19. My data is already trusted and validated.
# I want to create a model without validation.
s = Student.model_construct(
    name="Ali", age="invalid", grade=100
)
# s.age = "invalid", s.grade = 100
# WARNING: Never use for untrusted request data.
# Not necessarily faster than normal validation.

# 28. My model references a class defined later.
class Teacher(BaseModel):
    name: str
    classroom: "Classroom"

class Classroom(BaseModel):
    room_number: int

Teacher.model_rebuild()
teacher = Teacher(
    name="Ahmed", classroom={"room_number": 101}
)
# Resolves forward references and rebuilds schema.
# Pydantic resolves many references automatically.

# ==========================================
# 5. MODEL INFORMATION — INSPECT THE MODEL
# ==========================================

# 20. I want to generate a JSON schema.
# Useful for Swagger, OpenAPI and structured AI output.
schema = Student.model_json_schema()
# Contains properties, types, constraints,
# required fields and default values.

# 21. I want information about defined fields.
Student.model_fields.keys()
# name, age, grade, email, active

Student.model_fields["grade"].default
# 8
Student.model_fields["name"].is_required()
# True
Student.model_fields["grade"].is_required()
# False
# Access through the class, not the instance.

# 22. I want to know which fields the client supplied.
s = Student(name="Ali", age=14)
s.model_fields_set
# {"name", "age"}

s = Student(name="Ali", age=14, grade=8)
s.model_fields_set
# {"name", "age", "grade"}
# Explicit defaults are also included.

# 23. I want to access additional/unknown fields.
class FlexibleStudent(BaseModel):
    model_config = ConfigDict(extra="allow")
    name: str

s = FlexibleStudent(name="Ali", city="Dubai", grade=8)
s.model_extra
# {"city": "Dubai", "grade": 8}

# ==========================================
# 6. ERROR HANDLING — HANDLE INVALID DATA
# ==========================================

# 25. I want detailed validation error information.
try:
    Student(name="Ali", age=-5)
except ValidationError as e:
    print(e.errors())
# Partial output:
# [{
#   "type": "greater_than_equal",
#   "loc": ("age",),
#   "msg": "Input should be greater than or equal to 5",
#   "input": -5
# }]

# 26. I want to count validation errors.
try:
    Student(age=-5, grade=100)
except ValidationError as e:
    print(e.error_count())
# 3: missing name, invalid age, invalid grade.

# 27. I want validation errors as a JSON string.
try:
    Student(name="Ali", age=-5)
except ValidationError as e:
    print(e.json())
# JSON string containing validation error details.

# ==========================================
# 7. TYPE ADAPTER — WITHOUT BASEMODEL
# ==========================================

# 29. I want to validate a list without a model.
adapter = TypeAdapter(list[int])
adapter.validate_python(["1", "2", "3"])
# [1, 2, 3]

# 30. I want to validate a JSON array.
adapter = TypeAdapter(list[int])
adapter.validate_json('[1, 2, 3]')
# [1, 2, 3]

# 31. I want to serialize validated Python data.
adapter = TypeAdapter(list[Student])
students = adapter.validate_python([
    {"name": "Ali", "age": 14},
    {"name": "Sara", "age": 13}
])
adapter.dump_python(students, exclude_unset=True)
# [{"name": "Ali", "age": 14},
#  {"name": "Sara", "age": 13}]

# 32. I want to serialize data into JSON bytes.
adapter = TypeAdapter(list[int])
adapter.dump_json([1, 2, 3])
# b'[1,2,3]'
# TypeAdapter.dump_json() returns bytes.
# BaseModel.model_dump_json() returns str.

# 33. I want a JSON schema without a BaseModel.
adapter = TypeAdapter(list[int])
adapter.json_schema()
# {"items": {"type": "integer"}, "type": "array"}

# ==========================================
# QUICK MEMORY RULES
# ==========================================
# dump       = Data OUT
# validate   = Data IN
# copy       = Duplicate or update
# construct  = Create without validation
# schema     = Describe structure
# fields     = Inspect model
# errors     = Inspect validation failures
# TypeAdapter = Validate without BaseModel

# ==========================================
# IMPORTANT DIFFERENCES
# ==========================================
# exclude_unset    -> Not provided by client
# exclude_none     -> Value is None
# exclude_defaults -> Value equals default
#
# model_dump()      -> Python dictionary
# model_dump_json() -> JSON string
# dump_json()       -> JSON bytes (TypeAdapter)
#
# model_validate()  -> Validates data
# model_construct() -> Skips validation
#
# model_copy()          -> Shallow copy
# model_copy(deep=True) -> Deep copy
# model_copy(update=..) -> Update without validation