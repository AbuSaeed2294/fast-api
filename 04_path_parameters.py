
from fastapi import FastAPI, Path, HTTPException
from typing import Annotated, Literal
from enum import Enum
from uuid import UUID

app = FastAPI(title="FastAPI - Path Parameters Revision")


# ==========================================================
# 01. BASIC STRING PATH PARAMETER
# ==========================================================

@app.get("/examples/string/{name}")
def string_path(name: str):

    # {name} is a dynamic part of the URL.
    # FastAPI extracts the value automatically.
    # The route and function parameter names match.

    return {"name": name}


# GET /examples/string/Ali
# Output: {"name": "Ali"}

# GET /examples/string/Sara
# Output: {"name": "Sara"}



# ==========================================================
# 02. INTEGER PATH PARAMETER
# ==========================================================

@app.get("/examples/integer/{student_id}")
def integer_path(student_id: int):

    # FastAPI extracts student_id from the URL.
    # FastAPI converts the string value into an integer.
    # Invalid integers cause a validation error.

    return {"student_id": student_id}


# GET /examples/integer/10
# Output: {"student_id": 10}

# GET /examples/integer/abc
# Output: 422 - Invalid integer.

# GET /examples/integer/-5
# Output: {"student_id": -5}
# Type validation alone does not prevent negative IDs.



# ==========================================================
# 03. MULTIPLE PATH PARAMETERS
# ==========================================================

@app.get("/schools/{school_id}/students/{student_id}")
def multiple_path(
    school_id: int,
    student_id: int
):

    # A route can contain multiple path parameters.
    # FastAPI extracts and validates each independently.

    return {
        "school_id": school_id,
        "student_id": student_id
    }


# GET /schools/1/students/5
# Output: {"school_id": 1, "student_id": 5}

# GET /schools/2/students/10
# Output: {"school_id": 2, "student_id": 10}

# GET /schools/abc/students/5
# Output: 422 - Invalid school_id.



# ==========================================================
# 04. COMBINING PATH AND QUERY PARAMETERS
# ==========================================================

@app.get("/schools/{school_id}/students")
def path_and_query(
    school_id: int,
    grade: int | None = None,
    limit: int = 10
):

    # school_id is a path parameter because it
    # is declared inside the route path.

    # grade and limit are query parameters because
    # they are simple types not declared in the path.

    # Path parameters identify resources.
    # Query parameters provide additional options.

    return {
        "school_id": school_id,
        "grade": grade,
        "limit": limit
    }


# GET /schools/2/students
# Output: {"school_id": 2, "grade": null, "limit": 10}

# GET /schools/2/students?grade=8&limit=5
# Output: {"school_id": 2, "grade": 8, "limit": 5}



# ==========================================================
# 05. NUMERIC VALIDATION USING PATH()
# ==========================================================

@app.get("/examples/positive-id/{student_id}")
def positive_id(
    student_id: Annotated[int, Path(gt=0)]
):

    # Annotated attaches metadata to a Python type.
    # int defines the expected data type.
    # Path() defines additional validation rules.

    # gt = greater than
    # ge = greater than or equal to
    # lt = less than
    # le = less than or equal to

    # student_id must be greater than zero.

    return {"student_id": student_id}


# GET /examples/positive-id/5
# Output: {"student_id": 5}

# GET /examples/positive-id/0
# Output: 422 - Validation Error.

# GET /examples/positive-id/-5
# Output: 422 - Validation Error.



# ==========================================================
# 06. MINIMUM AND MAXIMUM VALUE VALIDATION
# ==========================================================

@app.get("/examples/grade/{grade}")
def grade_validation(
    grade: Annotated[int, Path(ge=1, le=12)]
):

    # ge=1 means minimum allowed value is 1.
    # le=12 means maximum allowed value is 12.
    # Both boundary values are included.

    return {"grade": grade}


# GET /examples/grade/8
# Output: {"grade": 8}

# GET /examples/grade/1
# Output: {"grade": 1}

# GET /examples/grade/12
# Output: {"grade": 12}

# GET /examples/grade/13
# Output: 422 - Validation Error.

# GET /examples/grade/0
# Output: 422 - Validation Error.



# ==========================================================
# 07. TRADITIONAL PATH() SYNTAX WITHOUT ANNOTATED
# ==========================================================

@app.get("/examples/traditional/{student_id}")
def traditional_path(
    student_id: int = Path(..., gt=0)
):

    # Traditional FastAPI syntax.
    # ... (Ellipsis) indicates a required parameter.
    # gt=0 ensures the value is positive.

    # Both approaches are supported.
    # Annotated is recommended for modern code.

    return {"student_id": student_id}


# GET /examples/traditional/5
# Output: {"student_id": 5}

# GET /examples/traditional/0
# Output: 422 - Validation Error.



# ==========================================================
# 08. STRING LENGTH VALIDATION
# ==========================================================

@app.get("/examples/name/{name}")
def name_validation(
    name: Annotated[
        str,
        Path(min_length=2, max_length=50)
    ]
):

    # min_length defines the minimum string length.
    # max_length defines the maximum string length.
    # The name must contain between 2 and 50 characters.

    return {"name": name}


# GET /examples/name/Ali
# Output: {"name": "Ali"}

# GET /examples/name/A
# Output: 422 - Minimum length is 2.



# ==========================================================
# 09. STRING PATTERN VALIDATION (REGULAR EXPRESSION)
# ==========================================================

@app.get("/examples/code/{code}")
def pattern_validation(
    code: Annotated[
        str,
        Path(pattern=r"^STU[0-9]{3}$")
    ]
):

    # pattern validates a string using regular expressions.

    # ^ means beginning of the string.
    # STU is the required prefix.
    # [0-9] allows numeric digits.
    # {3} requires exactly three digits.
    # $ means end of the string.

    return {"code": code}


# GET /examples/code/STU123
# Output: {"code": "STU123"}

# GET /examples/code/STU999
# Output: {"code": "STU999"}

# GET /examples/code/ABC123
# Output: 422 - Invalid pattern.

# GET /examples/code/STU12
# Output: 422 - Invalid pattern.



# ==========================================================
# 10. PATH PARAMETER WITH DOCUMENTATION
# ==========================================================

@app.get("/examples/documentation/{student_id}")
def path_documentation(
    student_id: Annotated[
        int,
        Path(
            gt=0,
            title="Student ID",
            description="Unique identifier of a student"
        )
    ]
):

    # title provides additional schema metadata.
    # description explains the purpose of the parameter.
    # FastAPI includes this information in OpenAPI.
    # Open /docs to view the parameter description.

    return {"student_id": student_id}


# GET /examples/documentation/5
# Output: {"student_id": 5}

# GET /examples/documentation/0
# Output: 422 - Validation Error.



# ==========================================================
# 11. RESTRICTING PATH PARAMETERS USING ENUM
# ==========================================================

class Department(str, Enum):

    SCIENCE = "science"
    ARTS = "arts"
    COMMERCE = "commerce"


@app.get("/departments/{department}")
def enum_path(department: Department):

    # Enum defines a fixed set of allowed values.
    # FastAPI validates the value automatically.
    # Swagger UI displays the available choices.

    # department is an Enum member.
    # department.value returns its underlying value.

    return {"department": department.value}


# GET /departments/science
# Output: {"department": "science"}

# GET /departments/arts
# Output: {"department": "arts"}

# GET /departments/commerce
# Output: {"department": "commerce"}

# GET /departments/sports
# Output: 422 - Value is not allowed.



# ==========================================================
# 12. RESTRICTING PATH PARAMETERS USING LITERAL
# ==========================================================

@app.get("/examples/status/{status}")
def literal_path(
    status: Literal["active", "inactive"]
):

    # Literal restricts values to predefined choices.
    # Useful when only a few values are allowed.

    # Enum is useful for reusable business constants.
    # Literal is useful for simple inline restrictions.

    return {"status": status}


# GET /examples/status/active
# Output: {"status": "active"}

# GET /examples/status/inactive
# Output: {"status": "inactive"}

# GET /examples/status/unknown
# Output: 422 - Validation Error.



# ==========================================================
# 13. UUID PATH PARAMETER
# ==========================================================

@app.get("/examples/uuid/{student_id}")
def uuid_path(student_id: UUID):

    # UUID = Universally Unique Identifier.
    # FastAPI automatically validates the UUID format.
    # Useful for database records and distributed systems.

    # A valid UUID does not guarantee that the resource
    # exists or that the client has permission to access it.

    return {"student_id": student_id}


# GET /examples/uuid/550e8400-e29b-41d4-a716-446655440000
# Output:
# {"student_id": "550e8400-e29b-41d4-a716-446655440000"}

# GET /examples/uuid/123
# Output: 422 - Invalid UUID.



# ==========================================================
# 14. CAPTURING A COMPLETE PATH USING :path
# ==========================================================

@app.get("/files/{file_path:path}")
def complete_path(file_path: str):

    # A normal path parameter captures one URL segment.
    # The :path converter can capture multiple segments
    # including forward slashes.

    # Useful for nested file paths.

    # This example only returns the path as text.
    # Validate resolved paths and access permissions
    # before accessing actual files.

    return {"file_path": file_path}


# GET /files/report.pdf
# Output: {"file_path": "report.pdf"}

# GET /files/documents/report.pdf
# Output: {"file_path": "documents/report.pdf"}

# GET /files/students/grade8/marks.pdf
# Output: {"file_path": "students/grade8/marks.pdf"}



# ==========================================================
# 15. ROUTE ORDERING - STATIC VS DYNAMIC ROUTES
# ==========================================================

# INCORRECT APPROACH:
#
# @app.get("/profiles/{student_id}")
# def get_profile(student_id: int):
#     return {"student_id": student_id}
#
# @app.get("/profiles/me")
# def get_my_profile():
#     return {"name": "Current student"}
#
# GET /profiles/me
# Output: 422 - FastAPI tries to convert "me" into int.
#
# The first matching route wins.
# Validation failure does not trigger another route search.


# CORRECT APPROACH:
# Declare the specific static route first.

@app.get("/profiles/me")
def get_my_profile():

    return {"name": "Current student"}


# Declare the general dynamic route afterward.

@app.get("/profiles/{student_id}")
def get_profile(student_id: int):

    return {"student_id": student_id}


# GET /profiles/me
# Output: {"name": "Current student"}

# GET /profiles/5
# Output: {"student_id": 5}



# ==========================================================
# SAMPLE DATA FOR REAL-WORLD IMPLEMENTATIONS
# ==========================================================

# Temporary in-memory data instead of a real database.

students = [
    {"id": 1, "name": "Ali", "grade": 8},
    {"id": 2, "name": "Sara", "grade": 7},
    {"id": 3, "name": "Ahmed", "grade": 8},
    {"id": 4, "name": "John", "grade": 9},
    {"id": 5, "name": "Mary", "grade": 8},
    {"id": 6, "name": "Omar", "grade": 7}
]



# ==========================================================
# 16. HANDLING URLS WITH AND WITHOUT PATH PARAMETERS
# ==========================================================

# Path parameters are always required.
# They cannot have default values.

# To support URLs with and without an ID,
# create separate endpoints.


@app.get("/students")
def get_all_students():

    # No path parameter is required.
    # Return the entire student collection.

    return students


@app.get("/students/{student_id}")
def get_student(
    student_id: Annotated[int, Path(gt=0)]
):

    # student_id is required for this route.

    # STEP 1: FastAPI validates the ID.

    # STEP 2: Search for the matching student.

    for student in students:

        if student["id"] == student_id:
            return student

    # STEP 3: If the student does not exist,
    # return HTTP 404.

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# GET /students
# Output: All six students.

# GET /students/2
# Output: {"id": 2, "name": "Sara", "grade": 7}

# GET /students/99
# Output: 404 - Student not found.

# GET /students/abc
# Output: 422 - Invalid integer.

# GET /students/0
# Output: 422 - Validation Error.



# ==========================================================
# 17. PATH PARAMETERS WITH DELETE REQUEST
# ==========================================================

@app.delete("/students/{student_id}")
def delete_student(
    student_id: Annotated[int, Path(gt=0)]
):

    # Path parameters are not limited to GET requests.

    # DELETE uses the ID to identify the resource
    # that needs to be removed.

    for index, student in enumerate(students):

        if student["id"] == student_id:

            # Remove the matching student.

            students.pop(index)

            return {
                "message": "Student deleted successfully",
                "student_id": student_id
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# DELETE /students/2
# Output:
# {
#     "message": "Student deleted successfully",
#     "student_id": 2
# }

# DELETE /students/99
# Output: 404 - Student not found.

# NOTE:
# This endpoint modifies the in-memory student list.
# Restart the server to restore the original records.



# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. Path parameters are dynamic parts of the URL path.

# 2. Path parameters are declared using curly brackets.
#    Example: /students/{student_id}

# 3. FastAPI extracts path parameters automatically.

# 4. Path parameters are required for their route.

# 5. Path parameters cannot have default values.

# 6. FastAPI automatically converts and validates
#    path parameter types.

# 7. Invalid path parameter values normally return 422.

# 8. If validation fails, the endpoint function
#    is not executed.

# 9. Path() provides additional validation and metadata.

# 10. Annotated is the recommended modern approach.

# 11. Multiple path parameters can exist in one route.

# 12. Path and query parameters can be combined.

# 13. Enum and Literal restrict allowed values.

# 14. UUID validates UUID-based identifiers.

# 15. A valid ID does not guarantee a resource exists.

# 16. Return 404 when the requested resource
#     does not exist.

# 17. Specific static routes should be declared
#     before conflicting dynamic routes.

# 18. Route matching follows declaration order.

# 19. Validation failure does not cause FastAPI
#     to try the next route.

# 20. The :path converter captures forward slashes.

# 21. Path parameters work with GET, POST, PUT,
#     PATCH, DELETE and other HTTP methods.

# 22. Path parameters identify resources.
#     Query parameters commonly filter resources.

# 23. FastAPI does not automatically retrieve
#     database records using path parameters.

# 24. Always check resource access permissions
#     in production applications.

# 25. Path parameters are automatically documented
#     in Swagger UI and OpenAPI.
