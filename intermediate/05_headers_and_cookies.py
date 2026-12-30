from fastapi import FastAPI, Header, Cookie, Request, Response, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Annotated, Literal
from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe
from uuid import uuid4
import time

app = FastAPI(title="FastAPI - Headers and Cookies")


# ==========================================================
# 01. REQUIRED HEADER
# ==========================================================


@app.get("/headers/required")
def required_header(x_client_id: Annotated[str, Header()]):

    return {"client_id": x_client_id}


# GET /headers/required
# Header: X-Client-ID: school-app
# Output: {"client_id": "school-app"}
#
# Missing header: HTTP 422.


# ==========================================================
# 02. OPTIONAL HEADER
# ==========================================================


@app.get("/headers/optional")
def optional_header(x_client_id: Annotated[str | None, Header()] = None):

    return {"client_id": x_client_id}


# GET /headers/optional
# Without header: {"client_id": null}


# ==========================================================
# 03. DEFAULT HEADER
# ==========================================================


@app.get("/headers/default")
def default_header(accept_language: Annotated[str, Header()] = "en"):

    return {"language": accept_language}


# Without header: {"language": "en"}
# Accept-Language: ar
# Output: {"language": "ar"}


# ==========================================================
# 04. TRADITIONAL HEADER SYNTAX
# ==========================================================


@app.get("/headers/traditional")
def traditional_header(x_client_id: str = Header(...)):

    return {"client_id": x_client_id}


# Header(...) means required.
# Annotated syntax is generally preferred.


# ==========================================================
# 05. AUTOMATIC UNDERSCORE CONVERSION
# ==========================================================


@app.get("/headers/conversion")
def header_conversion(user_agent: Annotated[str | None, Header()] = None):

    return {"user_agent": user_agent}


# Python: user_agent
# HTTP: User-Agent
#
# FastAPI converts underscores into hyphens.
# HTTP header names are case-insensitive.


# ==========================================================
# 06. DISABLE UNDERSCORE CONVERSION
# ==========================================================


@app.get("/headers/no-conversion")
def no_conversion(x_client_id: Annotated[str, Header(convert_underscores=False)]):

    return {"client_id": x_client_id}


# Expected header:
# x_client_id: school-app
#
# Some proxies reject underscore-based headers.
# Prefer the default conversion behavior.


# ==========================================================
# 07. HEADER ALIAS
# ==========================================================


@app.get("/headers/alias")
def header_alias(client: Annotated[str, Header(alias="X-Client-ID")]):

    return {"client": client}


# Header: X-Client-ID: school-app
# Output: {"client": "school-app"}


# ==========================================================
# 08. STRING HEADER VALIDATION
# ==========================================================


@app.get("/headers/string-validation")
def string_validation(x_client_id: Annotated[str, Header(min_length=3, max_length=50)]):

    return {"client_id": x_client_id}


# X-Client-ID: school-app -> HTTP 200
# X-Client-ID: ab         -> HTTP 422


# ==========================================================
# 09. NUMERIC HEADER VALIDATION
# ==========================================================


@app.get("/headers/numeric-validation")
def numeric_validation(x_api_version: Annotated[int, Header(ge=1, le=3)]):

    return {"version": x_api_version}


# X-API-Version: 2 -> {"version": 2}
# X-API-Version: 5 -> HTTP 422
#
# HTTP header values arrive as strings.
# FastAPI converts and validates them.


# ==========================================================
# 10. RESTRICTED HEADER VALUES
# ==========================================================


@app.get("/headers/literal")
def literal_header(x_language: Annotated[Literal["en", "ar"], Header()] = "en"):

    return {"language": x_language}


# X-Language: ar -> HTTP 200
# X-Language: fr -> HTTP 422


# ==========================================================
# 11. HEADER DOCUMENTATION
# ==========================================================


@app.get("/headers/documentation")
def documented_header(
    x_client_id: Annotated[
        str,
        Header(
            title="Client ID",
            description="Identifies the calling application",
            min_length=3,
        ),
    ],
):

    return {"client_id": x_client_id}


# Metadata appears in OpenAPI and Swagger.


# ==========================================================
# 12. MULTIPLE HEADERS
# ==========================================================


@app.get("/headers/multiple")
def multiple_headers(
    x_client_id: Annotated[str, Header()],
    accept_language: Annotated[str, Header()] = "en",
    authorization: Annotated[str | None, Header()] = None,
):

    return {
        "client_id": x_client_id,
        "language": accept_language,
        "has_authorization": authorization is not None,
    }


# Headers:
# X-Client-ID: school-app
# Accept-Language: ar
# Authorization: Bearer example-token
#
# Never unnecessarily return or log the actual token.


# ==========================================================
# 13. DUPLICATE HEADERS
# ==========================================================


@app.get("/headers/duplicate")
def duplicate_headers(x_tag: Annotated[list[str] | None, Header()] = None):

    return {"tags": x_tag}


# Headers:
# X-Tag: mathematics
# X-Tag: science
#
# Example output:
# {"tags": ["mathematics", "science"]}
#
# Intermediaries may combine repeated header fields.


# ==========================================================
# 14. READ HEADERS USING REQUEST
# ==========================================================


@app.get("/headers/request")
def request_headers(request: Request):

    return {
        "user_agent": request.headers.get("user-agent"),
        "language": request.headers.get("accept-language"),
        "client_id": request.headers.get("x-client-id"),
    }


# Request.headers provides direct header access.
# No automatic parameter validation or documentation.


# ==========================================================
# 15. PYDANTIC HEADER MODEL
# ==========================================================


class CommonHeaders(BaseModel):

    x_client_id: str = Field(min_length=3)

    x_api_version: int = Field(default=1, ge=1)

    accept_language: str = "en"


@app.get("/headers/model")
def header_model(headers: Annotated[CommonHeaders, Header()]):

    return headers.model_dump()


# Header: X-Client-ID: school-app
#
# Output:
# {
#     "x_client_id": "school-app",
#     "x_api_version": 1,
#     "accept_language": "en"
# }
#
# Requires FastAPI 0.115.0 or newer.


# ==========================================================
# 16. REUSABLE HEADER DEPENDENCY
# ==========================================================


def get_client_id(x_client_id: Annotated[str, Header(min_length=3)]):

    return x_client_id


ClientIdDep = Annotated[str, Depends(get_client_id)]


@app.get("/headers/dependency")
def header_dependency(client_id: ClientIdDep):

    return {"client_id": client_id}


# Reuse the same header validation across endpoints.


# ==========================================================
# 17. AUTHORIZATION HEADER - DEMONSTRATION
# ==========================================================


@app.get("/headers/authorization")
def authorization_header(authorization: Annotated[str | None, Header()] = None):

    if authorization != "Bearer demo-token":

        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {"message": "Access granted"}


# Authorization: Bearer demo-token -> HTTP 200
# Missing or invalid token -> HTTP 401
#
# Hardcoded token is for learning only.
# Real applications should use secure authentication
# dependencies such as HTTPBearer or OAuth2 schemes.


# ==========================================================
# 18. ADD RESPONSE HEADERS
# ==========================================================


@app.get("/headers/response")
def response_headers(response: Response):

    students = ["Ali", "Sara", "Ahmed"]

    response.headers["X-Total-Count"] = str(len(students))

    response.headers["X-Request-ID"] = str(uuid4())

    return students


# Response headers:
# X-Total-Count: 3
# X-Request-ID: <generated UUID>
#
# Normal FastAPI response serialization remains active.


# ==========================================================
# 19. RESPONSE HEADERS USING JSONResponse
# ==========================================================


@app.get("/headers/json-response")
def custom_json_response():

    return JSONResponse(
        content={"message": "Success"},
        headers={"X-App-Name": "School API", "Cache-Control": "no-store"},
    )


# Direct JSONResponse bypasses automatic
# response-model validation and filtering.


# ==========================================================
# 20. REQUIRED COOKIE
# ==========================================================


@app.get("/cookies/required")
def required_cookie(session_id: Annotated[str, Cookie()]):

    return {"has_session": bool(session_id)}


# Cookie: session_id=abc123
# Output: {"has_session": true}
#
# Missing cookie: HTTP 422.
# Cookie presence alone does not prove authentication.


# ==========================================================
# 21. OPTIONAL COOKIE
# ==========================================================


@app.get("/cookies/optional")
def optional_cookie(session_id: Annotated[str | None, Cookie()] = None):

    return {"has_session": session_id is not None}


# Without cookie:
# {"has_session": false}


# ==========================================================
# 22. DEFAULT COOKIE
# ==========================================================


@app.get("/cookies/default")
def default_cookie(theme: Annotated[str, Cookie()] = "light"):

    return {"theme": theme}


# Without cookie: {"theme": "light"}
# Cookie: theme=dark
# Output: {"theme": "dark"}


# ==========================================================
# 23. COOKIE VALIDATION
# ==========================================================


@app.get("/cookies/validation")
def validated_cookie(theme: Annotated[Literal["light", "dark"], Cookie()] = "light"):

    return {"theme": theme}


# Cookie: theme=dark -> HTTP 200
# Cookie: theme=blue -> HTTP 422


# ==========================================================
# 24. COOKIE ALIAS
# ==========================================================


@app.get("/cookies/alias")
def cookie_alias(user_theme: Annotated[str, Cookie(alias="theme")] = "light"):

    return {"theme": user_theme}


# Reads cookie named "theme".
#
# Cookie names do not use the automatic underscore
# conversion behavior of Header().


# ==========================================================
# 25. READ COOKIES USING REQUEST
# ==========================================================


@app.get("/cookies/request")
def request_cookies(request: Request):

    return {
        "theme": request.cookies.get("theme", "light"),
        "has_session": "session_id" in request.cookies,
    }


# Direct access to incoming cookies.
# Avoid returning sensitive session cookie values.


# ==========================================================
# 26. PYDANTIC COOKIE MODEL
# ==========================================================


class Preferences(BaseModel):

    theme: Literal["light", "dark"] = "light"

    language: Literal["en", "ar"] = "en"


@app.get("/cookies/model")
def cookie_model(preferences: Annotated[Preferences, Cookie()]):

    return preferences.model_dump()


# Cookie: theme=dark; language=ar
#
# Output:
# {"theme": "dark", "language": "ar"}
#
# Requires FastAPI 0.115.0 or newer.


# ==========================================================
# 27. SET COOKIE
# ==========================================================


@app.post("/cookies/set")
def set_cookie(response: Response):

    response.set_cookie(key="theme", value="dark")

    return {"message": "Cookie created"}


# Response header:
# Set-Cookie: theme=dark; Path=/; SameSite=lax
#
# Browser stores the cookie when permitted.


# ==========================================================
# 28. SET MULTIPLE COOKIES
# ==========================================================


@app.post("/cookies/multiple")
def multiple_cookies(response: Response):

    response.set_cookie(key="theme", value="dark")

    response.set_cookie(key="language", value="ar")

    return {"message": "Preferences saved"}


# Response contains separate Set-Cookie headers.


# ==========================================================
# 29. COOKIE WITH MAX-AGE
# ==========================================================


@app.post("/cookies/max-age")
def cookie_max_age(response: Response):

    response.set_cookie(key="temporary_preference", value="dark", max_age=3600)

    return {"message": "Cookie expires in one hour"}


# Max-Age is measured in seconds.
# 3600 seconds = 1 hour.


# ==========================================================
# 30. COOKIE WITH EXPIRES
# ==========================================================


@app.post("/cookies/expires")
def cookie_expires(response: Response):

    expiry = datetime.now(timezone.utc) + timedelta(hours=1)

    response.set_cookie(key="expiry_demo", value="example", expires=expiry)

    return {"expires_at": expiry.isoformat()}


# Expires specifies an absolute expiration time.
# Max-Age takes precedence when both are supplied.


# ==========================================================
# 31. COOKIE WITH SECURITY ATTRIBUTES
# ==========================================================


@app.post("/cookies/secure")
def secure_cookie(response: Response):

    response.set_cookie(
        key="secure_demo",
        value="example",
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=3600,
        path="/",
    )

    return {"message": "Secure demo cookie created"}


# HttpOnly: JavaScript cannot read cookie directly.
# Secure: Normally sent only over HTTPS.
# SameSite: Controls cross-site cookie transmission.
#
# This is a demonstration cookie, not authentication.


# ==========================================================
# 32. CROSS-SITE COOKIE
# ==========================================================


@app.post("/cookies/cross-site")
def cross_site_cookie(response: Response):

    response.set_cookie(
        key="cross_site_demo",
        value="example",
        httponly=True,
        secure=True,
        samesite="none",
        max_age=3600,
    )

    return {"message": "Cross-site cookie configured"}


# SameSite=None requires Secure.
# Browser privacy policies may still block this cookie.
# Cross-site authentication also requires CSRF protection.


# ==========================================================
# 33. COOKIE PATH
# ==========================================================


@app.post("/cookies/path")
def path_cookie(response: Response):

    response.set_cookie(key="admin_theme", value="dark", path="/admin")

    return {"message": "Admin preference saved"}


@app.get("/admin/preferences")
def admin_preferences(admin_theme: Annotated[str, Cookie()] = "light"):

    return {"theme": admin_theme}


# Browser sends admin_theme to matching /admin paths.
# Cookie path is not a security boundary.


# ==========================================================
# 34. COOKIE DOMAIN
# ==========================================================


@app.post("/cookies/domain")
def domain_cookie(response: Response):

    response.set_cookie(
        key="school_theme", value="dark", domain="school.example.com", secure=True
    )

    return {"message": "Domain cookie configured"}


# Only works when served from a matching domain.
# A localhost browser will reject this example cookie.
#
# Omitting domain creates a host-only cookie.


# ==========================================================
# 35. DELETE COOKIE
# ==========================================================


@app.post("/cookies/delete")
def delete_cookie(response: Response):

    response.delete_cookie(key="theme", path="/")

    response.delete_cookie(key="language", path="/")

    return {"message": "Preferences deleted"}


# Match the original cookie name, path and domain.
# For authentication, also revoke the backend session.


# ==========================================================
# 36. DEMO COOKIE-BASED SESSION
# ==========================================================

# Temporary in-memory session storage.
# Real applications may use a database or Redis.

sessions = {}

SESSION_LIFETIME = 3600


@app.post("/session/demo-login")
def demo_login(response: Response):

    # Simulates an already verified student.
    # This endpoint does NOT authenticate credentials.

    session_id = token_urlsafe(32)

    sessions[session_id] = {
        "user_id": 1,
        "name": "Ali",
        "expires_at": time.time() + SESSION_LIFETIME,
    }

    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        secure=False,  # Local HTTP demonstration only.
        samesite="lax",
        max_age=SESSION_LIFETIME,
        path="/",
    )

    return {"message": "Demo session created"}


# Browser stores a random session identifier.
# Server stores the corresponding session data.


# ==========================================================
# 37. VALIDATE SESSION USING DEPENDENCY
# ==========================================================


def get_current_user(session_id: Annotated[str | None, Cookie()] = None):

    session = sessions.get(session_id)

    if session is None:

        raise HTTPException(status_code=401, detail="Invalid or missing session")

    if session["expires_at"] <= time.time():

        sessions.pop(session_id, None)

        raise HTTPException(status_code=401, detail="Session expired")

    return {"id": session["user_id"], "name": session["name"]}


CurrentUserDep = Annotated[dict, Depends(get_current_user)]


@app.get("/session/profile")
def session_profile(user: CurrentUserDep):

    return user


# Valid session:
# {"id": 1, "name": "Ali"}
#
# Missing, invalid or expired session:
# HTTP 401.
#
# Server validates the session on every request.


# ==========================================================
# 38. LOGOUT AND SESSION REVOCATION
# ==========================================================


@app.post("/session/logout")
def session_logout(
    response: Response, session_id: Annotated[str | None, Cookie()] = None
):

    # Remove the server-side session.

    sessions.pop(session_id, None)

    # Remove the browser cookie.

    response.delete_cookie(key="session_id", path="/", httponly=True, samesite="lax")

    return {"message": "Logged out"}


# Deleting the browser cookie alone is insufficient.
# Revoke the server-side session as well.
#
# Session example is educational, not production-ready.


# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. Headers contain HTTP request and response metadata.

# 2. Header() extracts incoming HTTP headers.

# 3. Header names are case-insensitive.

# 4. Header() converts underscores to hyphens by default.

# 5. alias specifies an explicit header name.

# 6. Header() supports validation and type conversion.

# 7. Missing required headers normally return HTTP 422.

# 8. list[str] can collect repeated header values.

# 9. Request.headers provides direct header access.

# 10. Pydantic models can group related headers.

# 11. Response.headers modifies outgoing headers.

# 12. JSONResponse bypasses response-model validation.

# 13. CORS expose_headers exposes custom response headers.

# 14. Cookie() extracts incoming cookie values.

# 15. Request.cookies provides direct cookie access.

# 16. Set-Cookie is a response header.

# 17. Cookie is a request header.

# 18. Browsers automatically send applicable cookies.

# 19. response.set_cookie() creates or updates cookies.

# 20. response.delete_cookie() expires cookies.

# 21. HttpOnly prevents direct JavaScript cookie access.

# 22. HttpOnly does not prevent all XSS attacks.

# 23. Secure restricts cookies to secure connections.

# 24. SameSite controls cross-site cookie transmission.

# 25. SameSite=None requires Secure.

# 26. Max-Age is measured in seconds.

# 27. Expires specifies an absolute expiration date.

# 28. Max-Age takes precedence over Expires.

# 29. Domain controls matching hosts.

# 30. Path controls matching URL paths.

# 31. Cookie paths are not security boundaries.

# 32. Cookies are not necessarily authentication tokens.

# 33. JWT can be transported inside a cookie.

# 34. localStorage is not automatically sent to servers.

# 35. JavaScript-readable tokens are exposed to XSS risk.

# 36. Cookie authentication requires CSRF consideration.

# 37. CORS does not replace authentication.

# 38. Same-site and same-origin are different concepts.

# 39. Server-side sessions require independent expiration.

# 40. Logout should revoke the backend session.

# 41. Never log sensitive tokens or session IDs.

# 42. Missing valid authentication should normally return 401.

# 43. Fetch uses credentials="include" for cross-origin cookies.

# 44. Axios uses withCredentials=true.

# 45. Cookie transmission depends on browser policies.
