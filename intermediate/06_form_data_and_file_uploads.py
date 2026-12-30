from fastapi import FastAPI, Form, File, UploadFile, HTTPException
from pydantic import BaseModel, Field, ConfigDict, ValidationError
from typing import Annotated, Literal
from pathlib import Path
from uuid import uuid4
from PIL import Image, UnidentifiedImageError
from pypdf import PdfReader
from pypdf.errors import PdfReadError

import csv
import io
import math

app = FastAPI(title="FastAPI - Forms and File Uploads")

MAX_SIZE = 5 * 1024 * 1024

CHUNK_SIZE = 1024 * 1024

UPLOAD_DIR = Path("uploads")

UPLOAD_DIR.mkdir(exist_ok=True)


# ==========================================================
# 01. REQUIRED FORM FIELDS
# ==========================================================


@app.post("/forms/required")
def required_form(name: Annotated[str, Form()], grade: Annotated[int, Form()]):

    return {"name": name, "grade": grade}


# Form data:
# name=Ali
# grade=8
#
# Output: {"name": "Ali", "grade": 8}
#
# Missing required field: HTTP 422.


# ==========================================================
# 02. OPTIONAL FORM FIELD
# ==========================================================


@app.post("/forms/optional")
def optional_form(
    name: Annotated[str, Form()], email: Annotated[str | None, Form()] = None
):

    return {"name": name, "email": email}


# Form data: name=Ali
# Output: {"name": "Ali", "email": null}


# ==========================================================
# 03. DEFAULT FORM VALUE
# ==========================================================


@app.post("/forms/default")
def default_form(name: Annotated[str, Form()], grade: Annotated[int, Form()] = 8):

    return {"name": name, "grade": grade}


# Form data: name=Ali
# Output: {"name": "Ali", "grade": 8}


# ==========================================================
# 04. TRADITIONAL FORM SYNTAX
# ==========================================================


@app.post("/forms/traditional")
def traditional_form(name: str = Form(...), grade: int = Form(8)):

    return {"name": name, "grade": grade}


# Form(...) means required.
# Annotated syntax is generally preferred.


# ==========================================================
# 05. FORM VALIDATION
# ==========================================================


@app.post("/forms/validation")
def validated_form(
    name: Annotated[str, Form(min_length=2, max_length=50)],
    age: Annotated[int, Form(ge=5, le=100)],
    grade: Annotated[int, Form(ge=1, le=12)],
):

    return {"name": name, "age": age, "grade": grade}


# Valid: name=Ali, age=14, grade=8
# Invalid: grade=20 -> HTTP 422.


# ==========================================================
# 06. FORM FIELD ALIAS
# ==========================================================


@app.post("/forms/alias")
def alias_form(student_name: Annotated[str, Form(alias="studentName")]):

    return {"name": student_name}


# Frontend field: studentName=Ali
# Python variable: student_name


# ==========================================================
# 07. RESTRICTED FORM VALUES
# ==========================================================


@app.post("/forms/literal")
def literal_form(language: Annotated[Literal["en", "ar"], Form()] = "en"):

    return {"language": language}


# language=ar -> HTTP 200
# language=fr -> HTTP 422


# ==========================================================
# 08. MULTIPLE VALUES USING SAME FORM FIELD
# ==========================================================


@app.post("/forms/list")
def list_form(subjects: Annotated[list[str], Form()]):

    return {"subjects": subjects}


# Form data:
# subjects=Mathematics
# subjects=Science
#
# Output:
# {"subjects": ["Mathematics", "Science"]}


# ==========================================================
# 09. PYDANTIC FORM MODEL
# ==========================================================


class StudentForm(BaseModel):

    name: str = Field(min_length=2, max_length=50)

    age: int = Field(ge=5, le=100)

    grade: int = Field(ge=1, le=12)

    city: str = "Dubai"


@app.post("/forms/model")
def model_form(student: Annotated[StudentForm, Form()]):

    return student.model_dump()


# Form data:
# name=Ali, age=14, grade=8
#
# Requires FastAPI 0.113.0 or newer.


# ==========================================================
# 10. FORBID EXTRA FORM FIELDS
# ==========================================================


class StrictStudentForm(BaseModel):

    model_config = ConfigDict(extra="forbid")

    name: str

    grade: int


@app.post("/forms/strict")
def strict_form(student: Annotated[StrictStudentForm, Form()]):

    return student.model_dump()


# name=Ali, grade=8 -> HTTP 200
# name=Ali, grade=8, unknown=test -> HTTP 422
#
# Requires FastAPI 0.114.0 or newer.


# ==========================================================
# 11. RECEIVE FILE AS BYTES
# ==========================================================


@app.post("/files/bytes")
def file_bytes(file: Annotated[bytes, File()]):

    return {"size": len(file)}


# Multipart field: file
#
# Entire file content is loaded into memory.
# Suitable only for small, controlled uploads.


# ==========================================================
# 12. RECEIVE FILE USING UploadFile
# ==========================================================


@app.post("/files/upload")
async def upload_file(file: UploadFile):

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size": file.size,
    }


# Multipart field: file
#
# Example:
# {
#     "filename": "student.jpg",
#     "content_type": "image/jpeg",
#     "size": 256000
# }


# ==========================================================
# 13. UploadFile WITH File() METADATA
# ==========================================================


@app.post("/files/documentation")
async def documented_file(
    file: Annotated[UploadFile, File(description="Upload student photograph")],
):

    return {"filename": file.filename}


# File description appears in Swagger.


# ==========================================================
# 14. OPTIONAL FILE
# ==========================================================


@app.post("/files/optional")
async def optional_file(file: UploadFile | None = None):

    if file is None:

        return {"message": "No file uploaded"}

    return {"filename": file.filename}


# File is not required.


# ==========================================================
# 15. MULTIPLE FILES
# ==========================================================


@app.post("/files/multiple")
async def multiple_files(files: list[UploadFile]):

    return [{"filename": file.filename, "size": file.size} for file in files]


# Send multiple files using field name "files".


# ==========================================================
# 16. FORM DATA WITH FILE
# ==========================================================


@app.post("/files/student")
async def student_with_photo(
    name: Annotated[str, Form()],
    grade: Annotated[int, Form(ge=1, le=12)],
    photo: UploadFile,
):

    return {"name": name, "grade": grade, "photo": photo.filename}


# Multipart fields:
# name=Ali
# grade=8
# photo=student.jpg


# ==========================================================
# 17. FORM DATA WITH MULTIPLE FILES
# ==========================================================


@app.post("/files/certificates")
async def student_certificates(
    student_id: Annotated[int, Form(gt=0)], certificates: list[UploadFile]
):

    return {
        "student_id": student_id,
        "certificates": [file.filename for file in certificates],
    }


# Multipart fields:
# student_id=1
# certificates=certificate1.pdf
# certificates=certificate2.pdf


# ==========================================================
# 18. JSON OBJECT WITH FILE
# ==========================================================


@app.post("/files/json-and-file")
async def json_and_file(student: Annotated[str, Form()], photo: UploadFile):

    try:

        data = StudentForm.model_validate_json(student)

    except ValidationError:

        raise HTTPException(status_code=422, detail="Invalid student information")

    return {"student": data.model_dump(), "photo": photo.filename}


# Multipart text field "student":
# {"name":"Ali","age":14,"grade":8}
#
# Multipart file field "photo":
# student.jpg
#
# JSON is transmitted as text inside multipart data.


# ==========================================================
# 19. READ FILE CONTENT
# ==========================================================


@app.post("/files/read")
async def read_file(file: UploadFile):

    # Read at most the allowed size plus one byte.

    content = await file.read(MAX_SIZE + 1)

    if len(content) > MAX_SIZE:

        raise HTTPException(status_code=413, detail="File too large")

    return {"filename": file.filename, "size": len(content)}


# read() without an argument reads all remaining bytes.
# Limiting the read prevents unbounded allocation here.


# ==========================================================
# 20. READ FILE IN CHUNKS
# ==========================================================


@app.post("/files/chunks")
async def read_chunks(file: UploadFile):

    total_size = 0

    chunk_count = 0

    while chunk := await file.read(CHUNK_SIZE):

        total_size += len(chunk)

        if total_size > MAX_SIZE:

            raise HTTPException(status_code=413, detail="File too large")

        chunk_count += 1

    return {"size": total_size, "chunks": chunk_count}


# CHUNK_SIZE = 1 MiB.
# Only one chunk is processed at a time.


# ==========================================================
# 21. RESET FILE POINTER
# ==========================================================


@app.post("/files/seek")
async def seek_file(file: UploadFile):

    first_read = await file.read(10)

    second_read = await file.read(10)

    await file.seek(0)

    third_read = await file.read(10)

    return {
        "first_read": first_read.hex(),
        "second_read": second_read.hex(),
        "after_seek": third_read.hex(),
    }


# Reading advances the file pointer.
# seek(0) moves it back to the beginning.
#
# hex() represents arbitrary binary data safely as text.


# ==========================================================
# 22. CLOSE FILE
# ==========================================================


@app.post("/files/close")
async def close_file(file: UploadFile):

    filename = file.filename

    await file.close()

    return {"filename": filename, "message": "File closed"}


# Do not attempt to read the file after closing it.


# ==========================================================
# 23. VALIDATE FILE SIZE
# ==========================================================


@app.post("/files/validate-size")
async def validate_size(file: UploadFile):

    if file.size is not None and file.size > MAX_SIZE:

        raise HTTPException(status_code=413, detail="Maximum file size is 5 MiB")

    total = 0

    while chunk := await file.read(CHUNK_SIZE):

        total += len(chunk)

        if total > MAX_SIZE:

            raise HTTPException(status_code=413, detail="Maximum file size is 5 MiB")

    return {"size": total}


# This limits endpoint processing.
# Also enforce request limits before multipart parsing.


# ==========================================================
# 24. VALIDATE DECLARED MIME TYPE
# ==========================================================


@app.post("/files/validate-type")
async def validate_type(file: UploadFile):

    allowed_types = {"image/jpeg", "image/png", "application/pdf"}

    if file.content_type not in allowed_types:

        raise HTTPException(status_code=415, detail="Unsupported file type")

    return {"message": "Declared MIME type accepted"}


# MIME type is client-supplied.
# It is not proof of actual file content.


# ==========================================================
# 25. VALIDATE FILE EXTENSION
# ==========================================================


@app.post("/files/validate-extension")
async def validate_extension(file: UploadFile):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in {".jpg", ".jpeg", ".png", ".pdf"}:

        raise HTTPException(status_code=415, detail="Unsupported extension")

    return {"extension": extension}


# File extensions can be falsified.
# Use only as a preliminary check.


# ==========================================================
# 26. VALIDATE PDF SIGNATURE
# ==========================================================


@app.post("/files/validate-pdf")
async def validate_pdf(file: UploadFile):

    signature = await file.read(5)

    if signature != b"%PDF-":

        raise HTTPException(status_code=415, detail="Invalid PDF signature")

    await file.seek(0)

    return {"message": "PDF signature accepted"}


# A valid signature does not guarantee a safe PDF.


# ==========================================================
# 27. SAVE FILE WITH GENERATED NAME AND SIZE LIMIT
# ==========================================================


@app.post("/files/save", status_code=201)
def save_file(file: UploadFile):

    # Generate a server-controlled filename.

    filename = f"{uuid4().hex}.bin"

    destination = UPLOAD_DIR / filename

    total_size = 0

    created = False

    try:

        # Exclusive creation prevents overwriting.

        with destination.open("xb") as output:

            created = True

            while chunk := file.file.read(CHUNK_SIZE):

                total_size += len(chunk)

                if total_size > MAX_SIZE:

                    raise HTTPException(status_code=413, detail="File too large")

                output.write(chunk)

    except Exception:

        # Remove incomplete files after failure.

        if created:

            destination.unlink(missing_ok=True)

        raise

    return {"file_id": filename, "size": total_size}


# Synchronous endpoint performs blocking disk I/O.
# Original filename is never used as a storage path.
#
# Files remain in uploads/ until manually cleaned up.
# Production requires authorization, quotas, scanning,
# retention rules and appropriate storage permissions.


# ==========================================================
# 28. REUSABLE BOUNDED FILE READER
# ==========================================================


def read_small_file(file: UploadFile) -> bytes:

    content = file.file.read(MAX_SIZE + 1)

    if len(content) > MAX_SIZE:

        raise HTTPException(status_code=413, detail="File too large")

    return content


# Reusable synchronous helper for small files.
# Maximum allocation is bounded by MAX_SIZE + 1.


# ==========================================================
# 29. PROCESS CSV FILE
# ==========================================================


@app.post("/ai/analyze-csv")
def analyze_csv(file: UploadFile):

    content = read_small_file(file)

    try:

        text = content.decode("utf-8-sig")

        reader = csv.DictReader(io.StringIO(text))

        if not {"name", "marks"}.issubset(reader.fieldnames or []):

            raise ValueError("Missing CSV columns")

        marks = []

        for row in reader:

            mark = float(row["marks"])

            if not math.isfinite(mark) or not 0 <= mark <= 100:

                raise ValueError("Invalid marks")

            marks.append(mark)

            if len(marks) > 10000:

                raise ValueError("Too many rows")

        if not marks:

            raise ValueError("Empty CSV")

    except (UnicodeDecodeError, ValueError, TypeError, csv.Error):

        raise HTTPException(status_code=422, detail="Invalid CSV data")

    return {
        "students": len(marks),
        "average_marks": sum(marks) / len(marks),
        "highest_marks": max(marks),
        "lowest_marks": min(marks),
    }


# CSV:
# name,marks
# Ali,95
# Sara,85
# Ahmed,90
#
# Average: 90.0


# ==========================================================
# 30. PROCESS IMAGE FILE
# ==========================================================


@app.post("/ai/analyze-image")
def analyze_image(file: UploadFile):

    content = read_small_file(file)

    try:

        with Image.open(io.BytesIO(content)) as image:

            if image.format not in {"JPEG", "PNG"}:

                raise HTTPException(
                    status_code=415, detail="Only JPEG and PNG supported"
                )

            if image.width * image.height > 20_000_000:

                raise HTTPException(
                    status_code=413, detail="Image dimensions too large"
                )

            result = {
                "format": image.format,
                "width": image.width,
                "height": image.height,
                "mode": image.mode,
            }

            # Check image integrity.

            image.verify()

            return result

    except Image.DecompressionBombError:

        raise HTTPException(status_code=413, detail="Image dimensions too large")

    except (UnidentifiedImageError, OSError, SyntaxError):

        raise HTTPException(status_code=422, detail="Invalid image")


# Requires Pillow.
# Reads image metadata and checks basic integrity.
# No trained ML model is used yet.


# ==========================================================
# 31. PROCESS PDF FILE
# ==========================================================


@app.post("/ai/analyze-pdf")
def analyze_pdf(file: UploadFile):

    content = read_small_file(file)

    if not content.startswith(b"%PDF-"):

        raise HTTPException(status_code=415, detail="Invalid PDF signature")

    try:

        reader = PdfReader(io.BytesIO(content))

        if reader.is_encrypted:

            raise HTTPException(status_code=422, detail="Encrypted PDFs not supported")

        if len(reader.pages) > 20:

            raise HTTPException(status_code=413, detail="Maximum 20 pages allowed")

        text = "\n".join(page.extract_text() or "" for page in reader.pages)

        return {
            "pages": len(reader.pages),
            "characters": len(text),
            "preview": text[:500],
        }

    except (PdfReadError, ValueError):

        raise HTTPException(status_code=422, detail="Unable to process PDF")


# Requires pypdf.
# Extracts text from a small text-based PDF.
# Scanned PDFs may require OCR.
#
# Page and upload limits are preliminary safeguards.
# Untrusted document processing also requires CPU,
# memory and execution-time limits.


# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. Form() extracts HTML form fields.

# 2. File() declares multipart file inputs.

# 3. UploadFile represents an uploaded file.

# 4. python-multipart parses form and multipart data.

# 5. JSON is normally application/json.

# 6. Text-only forms commonly use
#    application/x-www-form-urlencoded.

# 7. File uploads commonly use multipart/form-data.

# 8. Multipart requests contain separate parts.

# 9. Form() supports validation and aliases.

# 10. Pydantic models can validate form data.

# 11. bytes loads the entire file content into memory.

# 12. UploadFile uses a spooled temporary file.

# 13. UploadFile provides filename and content_type.

# 14. UploadFile.size provides parsed size when available.

# 15. await file.read() reads remaining bytes.

# 16. await file.read(n) reads up to n bytes.

# 17. await file.seek(0) resets the file pointer.

# 18. await file.close() closes the file.

# 19. file.file exposes the synchronous file object.

# 20. list[UploadFile] supports multiple files.

# 21. Form() and UploadFile can be combined.

# 22. JSON objects can be sent as multipart text fields.

# 23. model_validate_json() validates JSON strings.

# 24. Never trust client-supplied filenames.

# 25. Never trust MIME type alone.

# 26. File signatures provide preliminary validation.

# 27. HTTP 413 means content too large.

# 28. HTTP 415 means unsupported media type.

# 29. HTTP 422 indicates invalid input.

# 30. Generate unique server-side storage names.

# 31. Read large files in bounded chunks.

# 32. Remove incomplete files when saving fails.

# 33. UploadFile parsing occurs before endpoint execution.

# 34. Chunked reading is not raw network streaming.

# 35. Enforce upstream request size limits.

# 36. Avoid blocking disk I/O inside async endpoints.

# 37. Use object storage for scalable file storage.

# 38. Store file ownership and metadata in a database.

# 39. Use FormData when uploading files from React.

# 40. Do not manually set multipart Content-Type in Fetch.

# 41. The browser generates the multipart boundary.

# 42. CSV files can be processed using csv or pandas.

# 43. Images can be processed using Pillow.

# 44. PDF text can be extracted using pypdf.

# 45. CPU-intensive processing may require separate workers.
