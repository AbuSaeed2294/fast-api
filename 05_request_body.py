
from fastapi import FastAPI, Body, Path, HTTPException
from pydantic import BaseModel
from typing import Annotated

app = FastAPI(title="FastAPI - Request Body Revision")


# ==========================================================
# 01. REQUEST BODY USING A DICTIONARY
# ==========================================================

@app.post("/examples/dictionary")
def dictionary_body(student: dict):

    # FastAPI reads the JSON request body.
    # JSON object is converted into a Python dictionary.
    # No field-specific validation is performed.
    # Useful for receiving flexible JSON objects.

    return student


# POST /examples/dictionary
#
# Request body:
# {"name": "Ali", "grade": 8}
#
# Output:
# {"name": "Ali", "grade": 8}


# Request body:
# {"name": 123, "grade": "hello"}
#
# Output:
# {"name": 123, "grade": "hello"}
#
# A plain dict does not validate individual field types.



# ==========================================================
# 02. REQUEST BODY USING A PYDANTIC MODEL
# ==========================================================

class Student(BaseModel):

    # Both fields are required.

    name: str
    grade: int


@app.post("/examples/model")
def model_body(student: Student):

    # FastAPI recognizes Student as a Pydantic model.
    # It reads the data from the request body.
    # Pydantic validates the individual fields.
    # This is the recommended approach for structured data.

    return student


# POST /examples/model
#
# Request body:
# {"name": "Ali", "grade": 8}
#
# Output:
# {"name": "Ali", "grade": 8}


# Request body:
# {"name": "Ali"}
#
# Output: 422 - grade is required.


# Request body:
# {"name": "Ali", "grade": "hello"}
#
# Output: 422 - Invalid integer.



# ==========================================================
# 03. ACCESSING MODEL VALUES AND CONVERTING TO DICTIONARY
# ==========================================================

@app.post("/examples/model-dump")
def model_dump_example(student: Student):

    # Access Pydantic fields using dot notation.

    name = student.name
    grade = student.grade

    # Convert the Pydantic object into a dictionary.
    # model_dump() is the Pydantic v2 method.
    # Older Pydantic versions commonly used .dict().

    student_data = student.model_dump()

    return {
        "name": name,
        "grade": grade,
        "student_data": student_data
    }


# POST /examples/model-dump
#
# Request body:
# {"name": "Ali", "grade": 8}
#
# Output:
# {
#     "name": "Ali",
#     "grade": 8,
#     "student_data": {
#         "name": "Ali",
#         "grade": 8
#     }
# }



# ==========================================================
# 04. REQUIRED, OPTIONAL AND DEFAULT FIELDS
# ==========================================================

class StudentDetails(BaseModel):

    # Required fields.

    name: str
    age: int

    # Optional field with None as its default value.

    email: str | None = None

    # Fields with default values.

    grade: int = 8
    active: bool = True


@app.post("/examples/optional-fields")
def optional_fields(student: StudentDetails):

    # Pydantic automatically applies default values
    # when the client omits those fields.

    return student


# POST /examples/optional-fields
#
# Request body:
# {"name": "Ali", "age": 14}
#
# Output:
# {
#     "name": "Ali",
#     "age": 14,
#     "email": null,
#     "grade": 8,
#     "active": true
# }


# Request body:
# {"name": "Ali", "age": 14, "grade": 9}
#
# Output: grade becomes 9 instead of the default 8.


# Request body:
# {"name": "Ali"}
#
# Output: 422 - age is required.



# ==========================================================
# 05. REQUIRED BUT NULLABLE FIELD
# ==========================================================

class StudentContact(BaseModel):

    name: str

    # None is an allowed value.
    # However, there is no default value.
    # Therefore, email must be present in the request.

    email: str | None


@app.post("/examples/nullable-field")
def nullable_field(student: StudentContact):

    return student


# POST /examples/nullable-field
#
# Request body:
# {"name": "Ali", "email": null}
#
# Output:
# {"name": "Ali", "email": null}


# Request body:
# {"name": "Ali"}
#
# Output: 422 - email field is missing.


# IMPORTANT:
# str | None         = Required but nullable.
# str | None = None  = Omittable and nullable.



# ==========================================================
# 06. EXPLICIT REQUEST BODY USING BODY()
# ==========================================================

@app.post("/examples/raw-body")
def raw_body(
    grade: Annotated[int, Body()]
):

    # Simple scalar parameters are normally inferred
    # as query parameters.

    # Body() explicitly tells FastAPI to read
    # the value from the request body.

    # The expected JSON body is a raw integer.

    return {"grade": grade}


# POST /examples/raw-body
#
# Request body:
# 8
#
# Output:
# {"grade": 8}


# Request body:
# {"grade": 8}
#
# Output: 422 - Expected an integer, not an object.



# ==========================================================
# 07. TRADITIONAL BODY() SYNTAX
# ==========================================================

@app.post("/examples/traditional-body")
def traditional_body(
    grade: int = Body(...)
):

    # Traditional FastAPI syntax without Annotated.
    # ... (Ellipsis) means the body value is required.

    # Both approaches are supported.
    # Annotated is recommended for modern FastAPI code.

    return {"grade": grade}


# POST /examples/traditional-body
#
# Request body:
# 8
#
# Output:
# {"grade": 8}



# ==========================================================
# 08. BODY WITH EMBED=TRUE
# ==========================================================

@app.post("/examples/embedded-value")
def embedded_value(
    grade: Annotated[int, Body(embed=True)]
):

    # embed=True wraps the value inside a JSON object.
    # The parameter name becomes the JSON key.

    return {"grade": grade}


# POST /examples/embedded-value
#
# Request body:
# {"grade": 8}
#
# Output:
# {"grade": 8}


# Request body:
# 8
#
# Output: 422 - Expected an embedded grade field.



# ==========================================================
# 09. EMBEDDING A PYDANTIC MODEL
# ==========================================================

@app.post("/examples/embedded-model")
def embedded_model(
    student: Annotated[Student, Body(embed=True)]
):

    # Normally, a single Pydantic model expects
    # its fields directly inside the JSON body.

    # embed=True wraps the entire model under
    # the parameter name: student.

    return student


# POST /examples/embedded-model
#
# Request body:
# {
#     "student": {
#         "name": "Ali",
#         "grade": 8
#     }
# }
#
# Output:
# {"name": "Ali", "grade": 8}


# Request body:
# {"name": "Ali", "grade": 8}
#
# Output: 422 - student field is missing.



# ==========================================================
# 10. NUMERIC VALIDATION USING BODY()
# ==========================================================

@app.post("/examples/numeric-validation")
def numeric_validation(
    grade: Annotated[
        int,
        Body(ge=1, le=12, embed=True)
    ]
):

    # Body() supports additional validation rules.

    # ge = greater than or equal to.
    # le = less than or equal to.
    # gt = greater than.
    # lt = less than.

    # grade must be between 1 and 12.

    return {"grade": grade}


# POST /examples/numeric-validation
#
# Request body:
# {"grade": 8}
#
# Output:
# {"grade": 8}


# Request body:
# {"grade": 15}
#
# Output: 422 - Maximum allowed value is 12.


# Request body:
# {"grade": 0}
#
# Output: 422 - Minimum allowed value is 1.



# ==========================================================
# 11. STRING VALIDATION USING BODY()
# ==========================================================

@app.post("/examples/string-validation")
def string_validation(
    name: Annotated[
        str,
        Body(
            min_length=2,
            max_length=50,
            embed=True
        )
    ]
):

    # min_length defines the minimum string length.
    # max_length defines the maximum string length.

    return {"name": name}


# POST /examples/string-validation
#
# Request body:
# {"name": "Ali"}
#
# Output:
# {"name": "Ali"}


# Request body:
# {"name": "A"}
#
# Output: 422 - Minimum length is 2.



# ==========================================================
# 12. REQUEST BODY WITH DOCUMENTATION
# ==========================================================

@app.post("/examples/documentation")
def body_documentation(
    grade: Annotated[
        int,
        Body(
            ge=1,
            le=12,
            embed=True,
            title="Student Grade",
            description="Grade level of the student"
        )
    ]
):

    # title and description provide schema metadata.
    # FastAPI includes this metadata in OpenAPI.
    # It can be viewed using Swagger UI (/docs).

    return {"grade": grade}


# POST /examples/documentation
#
# Request body:
# {"grade": 8}
#
# Output:
# {"grade": 8}



# ==========================================================
# 13. MULTIPLE REQUEST BODY PARAMETERS
# ==========================================================

class Parent(BaseModel):

    name: str
    phone: str


@app.post("/examples/multiple-body")
def multiple_body(
    student: Student,
    parent: Parent
):

    # An HTTP request contains one body.

    # FastAPI extracts multiple named objects
    # from that single JSON body.

    # The parameter names become JSON keys.

    return {
        "student": student,
        "parent": parent
    }


# POST /examples/multiple-body
#
# Request body:
# {
#     "student": {
#         "name": "Ali",
#         "grade": 8
#     },
#     "parent": {
#         "name": "Ahmed",
#         "phone": "0501234567"
#     }
# }
#
# Output: Both validated objects.


# If the parent object is missing:
# Output: 422 - parent is required.



# ==========================================================
# 14. COMBINING MODEL AND SCALAR BODY PARAMETERS
# ==========================================================

@app.post("/examples/model-and-scalar")
def model_and_scalar(
    student: Student,
    priority: Annotated[int, Body(ge=1, le=5)]
):

    # student is automatically inferred as a body.
    # Body() explicitly declares priority as a body.

    # Without Body(), priority would normally
    # be interpreted as a query parameter.

    return {
        "student": student,
        "priority": priority
    }


# POST /examples/model-and-scalar
#
# Request body:
# {
#     "student": {
#         "name": "Ali",
#         "grade": 8
#     },
#     "priority": 3
# }
#
# Output: Student object and priority.


# If priority is 10:
# Output: 422 - Validation Error.



# ==========================================================
# 15. REQUEST BODY CONTAINING A LIST OF SIMPLE VALUES
# ==========================================================

@app.post("/examples/list-of-integers")
def integer_list(
    grades: Annotated[list[int], Body()]
):

    # The request body contains a JSON array.
    # Every item must be a valid integer.

    return {
        "grades": grades,
        "total": len(grades)
    }


# POST /examples/list-of-integers
#
# Request body:
# [7, 8, 9]
#
# Output:
# {"grades": [7, 8, 9], "total": 3}


# Request body:
# [7, "hello", 9]
#
# Output: 422 - Invalid integer.



# ==========================================================
# 16. REQUEST BODY CONTAINING A LIST OF MODELS
# ==========================================================

@app.post("/examples/bulk-students")
def bulk_students(students: list[Student]):

    # The request body contains a JSON array.
    # Each object is validated using Student.

    # Commonly used for bulk registration,
    # batch operations and batch predictions.

    return {
        "total": len(students),
        "students": students
    }


# POST /examples/bulk-students
#
# Request body:
# [
#     {"name": "Ali", "grade": 8},
#     {"name": "Sara", "grade": 7}
# ]
#
# Output:
# {
#     "total": 2,
#     "students": [
#         {"name": "Ali", "grade": 8},
#         {"name": "Sara", "grade": 7}
#     ]
# }


# If any student contains an invalid field:
# Output: 422 - The request fails validation.



# ==========================================================
# 17. OPTIONAL REQUEST BODY
# ==========================================================

@app.post("/examples/optional-body")
def optional_body(
    student: Student | None = None
):

    # The entire request body is optional.
    # If no body is provided, student becomes None.

    if student is None:
        return {"message": "No student data provided"}

    return student


# POST /examples/optional-body
#
# Request body:
# {"name": "Ali", "grade": 8}
#
# Output:
# {"name": "Ali", "grade": 8}


# POST /examples/optional-body
# No request body.
#
# Output:
# {"message": "No student data provided"}



# ==========================================================
# 18. COMBINING PATH, QUERY AND BODY PARAMETERS
# ==========================================================

@app.put("/examples/combined/{student_id}")
def combined_parameters(

    # Path parameter.
    student_id: Annotated[int, Path(gt=0)],

    # Request body.
    student: Student,

    # Query parameter.
    notify: bool = False
):

    # FastAPI determines where each parameter
    # should come from.

    return {
        "student_id": student_id,
        "student": student,
        "notify": notify
    }


# PUT /examples/combined/5?notify=true
#
# Request body:
# {"name": "Ali", "grade": 9}
#
# Output:
# {
#     "student_id": 5,
#     "student": {
#         "name": "Ali",
#         "grade": 9
#     },
#     "notify": true
# }



# ==========================================================
# 19. PARTIAL REQUEST BODY USING EXCLUDE_UNSET
# ==========================================================

class StudentUpdate(BaseModel):

    name: str | None = None
    grade: int | None = None
    city: str | None = None


@app.patch("/examples/partial-update")
def partial_update(student: StudentUpdate):

    # model_dump() includes default values.

    all_fields = student.model_dump()

    # exclude_unset=True includes only fields
    # explicitly provided by the client.

    provided_fields = student.model_dump(
        exclude_unset=True
    )

    return {
        "all_fields": all_fields,
        "provided_fields": provided_fields
    }


# PATCH /examples/partial-update
#
# Request body:
# {"grade": 9}
#
# Output:
# {
#     "all_fields": {
#         "name": null,
#         "grade": 9,
#         "city": null
#     },
#     "provided_fields": {
#         "grade": 9
#     }
# }


# IMPORTANT:
# exclude_unset=True excludes omitted fields.
# Explicitly provided null values are still included.



# ==========================================================
# SAMPLE DATA FOR REAL-WORLD IMPLEMENTATIONS
# ==========================================================

# Temporary in-memory data instead of a database.

students = [
    {
        "id": 1,
        "name": "Ali",
        "grade": 8,
        "city": "Dubai"
    },
    {
        "id": 2,
        "name": "Sara",
        "grade": 7,
        "city": "Sharjah"
    }
]

next_student_id = 3


class StudentCreate(BaseModel):

    name: str
    grade: int
    city: str



# ==========================================================
# 20. REAL-WORLD IMPLEMENTATION - CREATE STUDENT
# ==========================================================

@app.post("/students", status_code=201)
def create_student(student: StudentCreate):

    global next_student_id

    # STEP 1: FastAPI receives and validates the body.

    # STEP 2: Convert the model into a dictionary.

    student_data = student.model_dump()

    # STEP 3: Generate a unique ID for this demo.

    new_student = {
        "id": next_student_id,
        **student_data
    }

    next_student_id += 1

    # STEP 4: Save the student in the temporary list.

    students.append(new_student)

    # STEP 5: Return the newly created resource.

    return new_student


# POST /students
#
# Request body:
# {
#     "name": "Ahmed",
#     "grade": 8,
#     "city": "Dubai"
# }
#
# Output: HTTP 201 Created
# {
#     "id": 3,
#     "name": "Ahmed",
#     "grade": 8,
#     "city": "Dubai"
# }
#
# Assuming this is the first creation request.



# ==========================================================
# 21. REAL-WORLD IMPLEMENTATION - FULL UPDATE USING PUT
# ==========================================================

@app.put("/students/{student_id}")
def replace_student(
    student_id: Annotated[int, Path(gt=0)],
    student: StudentCreate
):

    # PUT generally replaces the resource representation.
    # All required fields must be provided.

    for index, existing_student in enumerate(students):

        if existing_student["id"] == student_id:

            # Preserve the resource ID.
            # Replace the other fields.

            updated_student = {
                "id": student_id,
                **student.model_dump()
            }

            students[index] = updated_student

            return updated_student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# PUT /students/1
#
# Request body:
# {
#     "name": "Ali Ahmed",
#     "grade": 9,
#     "city": "Dubai"
# }
#
# Output:
# {
#     "id": 1,
#     "name": "Ali Ahmed",
#     "grade": 9,
#     "city": "Dubai"
# }


# Request body:
# {"grade": 9}
#
# Output: 422 - Required fields are missing.



# ==========================================================
# 22. REAL-WORLD IMPLEMENTATION - PARTIAL UPDATE USING PATCH
# ==========================================================

@app.patch("/students/{student_id}")
def patch_student(
    student_id: Annotated[int, Path(gt=0)],
    student: StudentUpdate
):

    # PATCH updates only the provided fields.

    changes = student.model_dump(exclude_unset=True)

    # The stored fields in this example are non-nullable.
    # Reject explicit null values before applying changes.

    if any(value is None for value in changes.values()):

        raise HTTPException(
            status_code=422,
            detail="Student fields cannot be null"
        )

    for existing_student in students:

        if existing_student["id"] == student_id:

            # Update only the explicitly provided fields.

            existing_student.update(changes)

            return existing_student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# PATCH /students/1
#
# Request body:
# {"grade": 10}
#
# Output:
# The student's grade becomes 10.
# All other existing fields remain unchanged.


# Request body:
# {"grade": null}
#
# Output: 422 - Student fields cannot be null.


# PATCH /students/99
#
# Request body:
# {"grade": 10}
#
# Output: 404 - Student not found.



# ==========================================================
# 23. VIEW STUDENTS AFTER CREATE AND UPDATE OPERATIONS
# ==========================================================

@app.get("/students")
def get_students():

    # Use this endpoint to verify the effects
    # of POST, PUT and PATCH requests.

    return students


# GET /students
#
# Output: All current student records.
#
# Restarting the server restores the original data.



# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. A request body carries data inside an HTTP request.

# 2. Request bodies commonly contain JSON data.

# 3. Request bodies are commonly used with:
#    POST, PUT and PATCH.

# 4. A plain dict receives a JSON object but does not
#    validate individual fields against a defined schema.

# 5. Pydantic models are recommended for structured data.

# 6. FastAPI automatically recognizes Pydantic models
#    as request bodies in ordinary endpoint declarations.

# 7. Simple scalar parameters are normally inferred
#    as query parameters unless declared otherwise.

# 8. Body() explicitly declares a body parameter.

# 9. Body(embed=True) wraps a single body parameter
#    under a named JSON key.

# 10. An HTTP request contains one body, but FastAPI
#     can extract multiple named body parameters.

# 11. Request bodies can contain JSON objects,
#     arrays and scalar values.

# 12. Pydantic validates fields and converts compatible
#     values into the expected Python types.

# 13. Invalid request data normally returns HTTP 422.

# 14. If automatic request validation fails,
#     the endpoint function is not executed.

# 15. model_dump() converts a Pydantic model
#     into a Python dictionary.

# 16. model_dump(exclude_unset=True) includes only
#     explicitly provided fields.

# 17. exclude_unset does not remove explicit null values.

# 18. Path, query and body parameters can exist
#     in the same endpoint.

# 19. Body() validates body parameters.
#     Field() validates individual model fields.

# 20. POST does not automatically save data.
#     The developer implements persistence.

# 21. POST does not automatically return HTTP 201.
#     Use status_code=201 when appropriate.

# 22. GET request bodies are discouraged because
#     clients and intermediaries may not support
#     them consistently.

# 23. Request bodies are not inherently secure.
#     Use HTTPS, authentication and authorization.

# 24. Request bodies are automatically documented
#     in Swagger UI and OpenAPI.
