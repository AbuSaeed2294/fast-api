
from fastapi import FastAPI, Query
from typing import Annotated, Literal

app = FastAPI(title="FastAPI - Query Parameters Revision")


# ==========================================================
# 01. REQUIRED QUERY PARAMETER
# ==========================================================

@app.get("/students/required")
def required_query(grade: int):

    # No default value means the parameter is required.
    # FastAPI automatically extracts grade from the URL.
    # FastAPI converts the string value into an integer.

    return {"grade": grade}


# GET /students/required?grade=8
# Output: {"grade": 8}

# GET /students/required
# Output: 422 - Required parameter is missing.

# GET /students/required?grade=abc
# Output: 422 - Invalid integer.



# ==========================================================
# 02. QUERY PARAMETER WITH DEFAULT VALUE
# ==========================================================

@app.get("/students/default")
def default_query(limit: int = 10):

    # The parameter is not required.
    # If the client does not provide limit, use 10.
    # Otherwise, use the value provided by the client.

    return {"limit": limit}


# GET /students/default
# Output: {"limit": 10}

# GET /students/default?limit=5
# Output: {"limit": 5}



# ==========================================================
# 03. OPTIONAL QUERY PARAMETER
# ==========================================================

@app.get("/students/optional")
def optional_query(grade: int | None = None):

    # The parameter can contain an integer or None.
    # If the client does not provide grade, use None.
    # Commonly used for optional filters.
    # Python None is converted into JSON null.

    return {"grade": grade}


# GET /students/optional?grade=8
# Output: {"grade": 8}

# GET /students/optional
# Output: {"grade": null}



# ==========================================================
# 04. MULTIPLE QUERY PARAMETERS
# ==========================================================

@app.get("/students/multiple")
def multiple_query(
    grade: int | None = None,
    city: str | None = None,
    limit: int = 10
):

    # FastAPI supports multiple query parameters.
    # ? starts the query string.
    # & separates multiple query parameters.
    # The order of parameters in the URL does not matter.

    return {
        "grade": grade,
        "city": city,
        "limit": limit
    }


# GET /students/multiple?grade=8&city=Dubai&limit=5
# Output: {"grade": 8, "city": "Dubai", "limit": 5}

# GET /students/multiple?city=Dubai
# Output: {"grade": null, "city": "Dubai", "limit": 10}

# GET /students/multiple
# Output: {"grade": null, "city": null, "limit": 10}



# ==========================================================
# 05. REQUIRED QUERY PARAMETER WITH VALIDATION
# ==========================================================

@app.get("/students/numeric-validation")
def numeric_validation(
    grade: Annotated[int, Query(ge=1, le=12)]
):

    # Annotated attaches additional metadata to a type.
    # int defines the expected data type.
    # Query() defines additional validation rules.

    # ge = greater than or equal to
    # gt = greater than
    # le = less than or equal to
    # lt = less than

    # grade must be between 1 and 12.
    # No default value means grade is required.

    return {"grade": grade}


# GET /students/numeric-validation?grade=8
# Output: {"grade": 8}

# GET /students/numeric-validation?grade=15
# Output: 422 - Maximum allowed value is 12.

# GET /students/numeric-validation?grade=0
# Output: 422 - Minimum allowed value is 1.

# GET /students/numeric-validation
# Output: 422 - Required parameter is missing.



# ==========================================================
# 06. VALIDATION WITHOUT ANNOTATED (TRADITIONAL SYNTAX)
# ==========================================================

@app.get("/students/traditional-validation")
def traditional_validation(
    grade: int = Query(..., ge=1, le=12)
):

    # This is the traditional FastAPI syntax.
    # ... (Ellipsis) means the parameter is required.
    # Query() defines additional validation rules.

    # Both traditional and Annotated syntax are supported.
    # Annotated is recommended for modern FastAPI code.

    return {"grade": grade}


# GET /students/traditional-validation?grade=8
# Output: {"grade": 8}

# GET /students/traditional-validation?grade=20
# Output: 422 - Validation Error.

# GET /students/traditional-validation
# Output: 422 - Required parameter is missing.



# ==========================================================
# 07. OPTIONAL QUERY PARAMETER WITH VALIDATION
# ==========================================================

@app.get("/students/optional-validation")
def optional_validation(
    grade: Annotated[int | None, Query(ge=1, le=12)] = None
):

    # The parameter is optional because its default is None.
    # If provided, grade must be between 1 and 12.
    # If not provided, its value will be None.

    return {"grade": grade}


# GET /students/optional-validation?grade=8
# Output: {"grade": 8}

# GET /students/optional-validation
# Output: {"grade": null}

# GET /students/optional-validation?grade=15
# Output: 422 - Validation Error.



# ==========================================================
# 08. DEFAULT VALUE WITH VALIDATION
# ==========================================================

@app.get("/students/default-validation")
def default_validation(
    limit: Annotated[int, Query(ge=1, le=100)] = 10
):

    # Default value is 10.
    # Minimum allowed value is 1.
    # Maximum allowed value is 100.
    # Commonly used for pagination.
    # Prevents clients from requesting too many records.

    return {"limit": limit}


# GET /students/default-validation
# Output: {"limit": 10}

# GET /students/default-validation?limit=50
# Output: {"limit": 50}

# GET /students/default-validation?limit=500
# Output: 422 - Maximum allowed value is 100.

# GET /students/default-validation?limit=0
# Output: 422 - Minimum allowed value is 1.



# ==========================================================
# 09. STRING LENGTH VALIDATION
# ==========================================================

@app.get("/students/string-validation")
def string_validation(
    search: Annotated[
        str | None,
        Query(min_length=2, max_length=50)
    ] = None
):

    # search is an optional string parameter.
    # Minimum string length is 2 characters.
    # Maximum string length is 50 characters.
    # Commonly used for search functionality.

    return {"search": search}


# GET /students/string-validation?search=Ali
# Output: {"search": "Ali"}

# GET /students/string-validation
# Output: {"search": null}

# GET /students/string-validation?search=A
# Output: 422 - Minimum length is 2.



# ==========================================================
# 10. STRING PATTERN VALIDATION (REGULAR EXPRESSION)
# ==========================================================

@app.get("/students/pattern-validation")
def pattern_validation(
    code: Annotated[str, Query(pattern=r"^[A-Z]{3}$")]
):

    # pattern uses a regular expression for validation.
    # ^ means beginning of the string.
    # [A-Z] allows uppercase English letters.
    # {3} requires exactly three characters.
    # $ means end of the string.

    return {"code": code}


# GET /students/pattern-validation?code=ABC
# Output: {"code": "ABC"}

# GET /students/pattern-validation?code=abc
# Output: 422 - Invalid pattern.

# GET /students/pattern-validation?code=ABCD
# Output: 422 - Invalid pattern.

# GET /students/pattern-validation?code=123
# Output: 422 - Invalid pattern.



# ==========================================================
# 11. QUERY PARAMETER ALIAS
# ==========================================================

@app.get("/students/alias")
def query_alias(
    student_name: Annotated[
        str | None,
        Query(alias="student-name")
    ] = None
):

    # alias defines the external query parameter name.
    # The client uses student-name in the URL.
    # Python uses student_name inside the function.
    # Useful when API naming differs from Python naming.

    return {"name": student_name}


# GET /students/alias?student-name=Ali
# Output: {"name": "Ali"}

# GET /students/alias
# Output: {"name": null}

# GET /students/alias?student_name=Ali
# Output: {"name": null}
# Reason: The expected parameter name is student-name.



# ==========================================================
# 12. QUERY PARAMETER WITH DOCUMENTATION
# ==========================================================

@app.get("/students/documentation")
def query_documentation(
    grade: Annotated[
        int,
        Query(
            ge=1,
            le=12,
            title="Student Grade",
            description="Filter students by grade level"
        )
    ]
):

    # title provides additional schema metadata.
    # description explains the purpose of the parameter.
    # FastAPI includes this metadata in OpenAPI.
    # The description is visible in Swagger UI (/docs).
    # These fields do not implement filtering automatically.

    return {"grade": grade}


# GET /students/documentation?grade=8
# Output: {"grade": 8}

# Open /docs to view the parameter documentation.



# ==========================================================
# 13. MULTIPLE VALUES FOR THE SAME QUERY PARAMETER
# ==========================================================

@app.get("/students/list")
def list_query(
    grades: Annotated[list[int] | None, Query()] = None
):

    # Query() explicitly declares this list as a
    # query parameter rather than a request body.

    # Repeat the same parameter name to send
    # multiple values.

    # Commonly used for multi-select filters.

    return {"grades": grades}


# GET /students/list?grades=7&grades=8
# Output: {"grades": [7, 8]}

# GET /students/list?grades=9
# Output: {"grades": [9]}

# GET /students/list
# Output: {"grades": null}

# GET /students/list?grades=7&grades=abc
# Output: 422 - Invalid integer.



# ==========================================================
# 14. BOOLEAN QUERY PARAMETER
# ==========================================================

@app.get("/students/boolean")
def boolean_query(active: bool = True):

    # FastAPI automatically converts supported string
    # values into Python True or False.

    # Common true values: true, 1, yes, on
    # Common false values: false, 0, no, off

    # Commonly used for enabling or disabling filters.

    return {"active": active}


# GET /students/boolean
# Output: {"active": true}

# GET /students/boolean?active=true
# Output: {"active": true}

# GET /students/boolean?active=false
# Output: {"active": false}

# GET /students/boolean?active=1
# Output: {"active": true}

# GET /students/boolean?active=0
# Output: {"active": false}

# GET /students/boolean?active=abc
# Output: 422 - Invalid boolean.



# ==========================================================
# 15. RESTRICTING QUERY PARAMETER VALUES USING LITERAL
# ==========================================================

@app.get("/students/literal")
def literal_query(
    sort_by: Literal["name", "grade", "id"] = "id",
    order: Literal["asc", "desc"] = "asc"
):

    # Literal restricts the parameter to specific values.
    # The client cannot provide arbitrary values.

    # sort_by allows only name, grade or id.
    # order allows only asc or desc.

    # Commonly used for sorting, status and categories.

    return {
        "sort_by": sort_by,
        "order": order
    }


# GET /students/literal
# Output: {"sort_by": "id", "order": "asc"}

# GET /students/literal?sort_by=name&order=desc
# Output: {"sort_by": "name", "order": "desc"}

# GET /students/literal?sort_by=salary
# Output: 422 - Value is not allowed.

# GET /students/literal?order=random
# Output: 422 - Value is not allowed.



# ==========================================================
# 16. COMBINING PATH AND QUERY PARAMETERS
# ==========================================================

@app.get("/schools/{school_id}/students")
def path_and_query(
    school_id: int,
    grade: int | None = None,
    limit: int = 10
):

    # school_id is a path parameter because
    # it is declared inside the route path.

    # grade and limit are query parameters because
    # they are not declared inside the route path.

    # Path parameters commonly identify resources.
    # Query parameters commonly filter resources.

    return {
        "school_id": school_id,
        "grade": grade,
        "limit": limit
    }


# GET /schools/1/students
# Output: {"school_id": 1, "grade": null, "limit": 10}

# GET /schools/1/students?grade=8&limit=5
# Output: {"school_id": 1, "grade": 8, "limit": 5}

# GET /schools/abc/students
# Output: 422 - Invalid school ID.



# ==========================================================
# SAMPLE DATA FOR REAL-WORLD USE CASES
# ==========================================================

# Temporary in-memory data instead of a real database.

students = [
    {"id": 1, "name": "Ali", "grade": 8, "city": "Dubai"},
    {"id": 2, "name": "Sara", "grade": 7, "city": "Dubai"},
    {"id": 3, "name": "Ahmed", "grade": 8, "city": "Sharjah"},
    {"id": 4, "name": "John", "grade": 9, "city": "Dubai"},
    {"id": 5, "name": "Mary", "grade": 8, "city": "Sharjah"},
    {"id": 6, "name": "Omar", "grade": 7, "city": "Dubai"}
]



# ==========================================================
# 17. FILTERING DATA USING QUERY PARAMETERS
# ==========================================================

@app.get("/students/filter")
def filter_students(
    grade: int | None = None,
    city: str | None = None
):

    # FastAPI extracts and validates query parameters.
    # The developer implements the actual filtering logic.

    result = students.copy()

    # Apply grade filter only if grade is provided.

    if grade is not None:
        result = [
            student for student in result
            if student["grade"] == grade
        ]

    # Apply city filter only if city is provided.
    # lower() makes the comparison case-insensitive.

    if city is not None:
        result = [
            student for student in result
            if student["city"].lower() == city.lower()
        ]

    return result


# GET /students/filter
# Output: All six students.

# GET /students/filter?grade=8
# Output: Ali, Ahmed, Mary.

# GET /students/filter?city=Dubai
# Output: Ali, Sara, John, Omar.

# GET /students/filter?grade=8&city=Dubai
# Output: Ali.

# GET /students/filter?grade=10
# Output: []



# ==========================================================
# 18. SEARCHING DATA USING QUERY PARAMETERS
# ==========================================================

@app.get("/students/search")
def search_students(
    search: Annotated[
        str | None, Query(min_length=2)
    ] = None
):

    # If search is not provided, return all students.

    if search is None:
        return students

    # lower() makes the search case-insensitive.
    # in checks whether the search text exists
    # anywhere inside the student's name.

    return [
        student for student in students
        if search.lower() in student["name"].lower()
    ]


# GET /students/search
# Output: All six students.

# GET /students/search?search=ali
# Output: Ali.

# GET /students/search?search=AH
# Output: Ahmed.

# GET /students/search?search=xyz
# Output: []

# GET /students/search?search=a
# Output: 422 - Minimum length is 2.



# ==========================================================
# 19. SORTING DATA USING QUERY PARAMETERS
# ==========================================================

@app.get("/students/sort")
def sort_students(
    sort_by: Literal["name", "grade", "id"] = "id",
    order: Literal["asc", "desc"] = "asc"
):

    # Literal restricts the allowed sorting fields.
    # sorted() returns a new sorted list.
    # lambda specifies which field to sort by.
    # reverse=True sorts in descending order.
    # reverse=False sorts in ascending order.

    return sorted(
        students,
        key=lambda student: student[sort_by],
        reverse=(order == "desc")
    )


# GET /students/sort?sort_by=name&order=asc
# Output order: Ahmed, Ali, John, Mary, Omar, Sara.

# GET /students/sort?sort_by=name&order=desc
# Output order: Sara, Omar, Mary, John, Ali, Ahmed.

# GET /students/sort?sort_by=id&order=desc
# Output order: Omar, Mary, John, Ahmed, Sara, Ali.

# GET /students/sort?sort_by=salary
# Output: 422 - Invalid sorting field.



# ==========================================================
# 20. PAGINATION USING SKIP AND LIMIT
# ==========================================================

@app.get("/students/pagination")
def paginate_students(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10
):

    # skip: Number of records to skip.
    # limit: Maximum number of records to return.

    # Python slicing syntax:
    # list[start:end]

    # Start index is skip.
    # End index is skip + limit.
    # The end index is excluded.

    return students[skip:skip + limit]


# GET /students/pagination?skip=0&limit=2
# Output: Ali, Sara.

# GET /students/pagination?skip=2&limit=2
# Output: Ahmed, John.

# GET /students/pagination?skip=4&limit=2
# Output: Mary, Omar.

# GET /students/pagination?skip=10&limit=2
# Output: []

# GET /students/pagination?skip=-1
# Output: 422 - Invalid skip.

# GET /students/pagination?limit=0
# Output: 422 - Invalid limit.



# ==========================================================
# 21. PAGINATION USING PAGE AND PAGE SIZE
# ==========================================================

@app.get("/students/page-pagination")
def page_pagination(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10
):

    # page represents the current page number.
    # page_size represents the records per page.

    # Convert page-based pagination into offset-based
    # pagination using the following formula.

    skip = (page - 1) * page_size

    return {
        "page": page,
        "page_size": page_size,
        "total": len(students),
        "data": students[skip:skip + page_size]
    }


# GET /students/page-pagination?page=1&page_size=2
# skip = (1 - 1) * 2 = 0
# Output data: Ali, Sara.

# GET /students/page-pagination?page=2&page_size=2
# skip = (2 - 1) * 2 = 2
# Output data: Ahmed, John.

# GET /students/page-pagination?page=3&page_size=2
# skip = (3 - 1) * 2 = 4
# Output data: Mary, Omar.

# GET /students/page-pagination?page=0
# Output: 422 - Invalid page number.



# ==========================================================
# 22. COMPLETE REAL-WORLD QUERY PARAMETER IMPLEMENTATION
# ==========================================================

@app.get("/students")
def get_students(

    # Optional grade filter with validation.
    grade: Annotated[
        int | None, Query(ge=1, le=12)
    ] = None,

    # Optional city filter.
    city: str | None = None,

    # Optional search with string validation.
    search: Annotated[
        str | None, Query(min_length=2, max_length=50)
    ] = None,

    # Restrict sorting to allowed fields.
    sort_by: Literal["id", "name", "grade"] = "id",

    # Restrict sorting direction.
    order: Literal["asc", "desc"] = "asc",

    # Pagination with numeric validation.
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10
):

    result = students.copy()

    # STEP 1: Filter by grade.

    if grade is not None:
        result = [
            s for s in result
            if s["grade"] == grade
        ]

    # STEP 2: Filter by city.

    if city is not None:
        result = [
            s for s in result
            if s["city"].lower() == city.lower()
        ]

    # STEP 3: Search by name.

    if search is not None:
        result = [
            s for s in result
            if search.lower() in s["name"].lower()
        ]

    # STEP 4: Sort the filtered records.

    result = sorted(
        result,
        key=lambda s: s[sort_by],
        reverse=(order == "desc")
    )

    # STEP 5: Count records before pagination.

    total = len(result)

    # STEP 6: Apply pagination.

    result = result[skip:skip + limit]

    # STEP 7: Return results and pagination metadata.

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "students": result
    }


# GET /students
# Output: All six students.

# GET /students?grade=8
# Output: Ali, Ahmed, Mary.

# GET /students?grade=8&city=Dubai
# Output: Ali.

# GET /students?search=ali
# Output: Ali.

# GET /students?sort_by=name&order=asc
# Output: Students sorted alphabetically.

# GET /students?skip=0&limit=2
# Output: Ali, Sara.

# GET /students?grade=8&sort_by=name&order=asc&limit=2
# Output: Ahmed, Ali.
# total: 3 (before pagination).

# GET /students?grade=20
# Output: 422 - Invalid grade.

# GET /students?limit=500
# Output: 422 - Invalid limit.



# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. Query parameters appear after ? in a URL.

# 2. Multiple query parameters are separated using &.

# 3. Simple typed function parameters that are not part
#    of the route path are generally inferred as
#    query parameters.

# 4. A parameter without a default value is required.

# 5. A parameter with a default value is not required.

# 6. int | None = None creates an optional integer.

# 7. Query() provides additional validation and metadata.

# 8. Annotated is the recommended modern approach
#    for attaching FastAPI metadata to Python types.

# 9. FastAPI automatically performs type conversion
#    and request validation.

# 10. Invalid query parameters normally return HTTP 422.

# 11. If request validation fails, the endpoint
#     function is not executed.

# 12. Use Query() explicitly for list query parameters.

# 13. Literal restricts values to predefined choices.

# 14. Query parameters are commonly used for:
#     - Filtering
#     - Searching
#     - Sorting
#     - Pagination

# 15. FastAPI does not automatically implement
#     filtering, searching, sorting or pagination.

# 16. Query parameters are not limited to GET requests.

# 17. Avoid passing passwords, tokens or other
#     sensitive information through query parameters.

# 18. Path parameters commonly identify resources.
#     Query parameters commonly provide extra options.

# 19. In production, filtering, sorting and pagination
#     should generally be performed in the database
#     rather than loading every record into Python.

# 20. Query parameters are automatically documented
#     in Swagger UI and OpenAPI.
