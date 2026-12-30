import os

from functools import lru_cache
from typing import Annotated, Literal

from fastapi import FastAPI, Depends
from dotenv import load_dotenv, dotenv_values

from pydantic import (
    BaseModel,
    Field,
    SecretStr,
    AliasChoices,
    ValidationError,
    model_validator,
)

from pydantic_settings import BaseSettings, SettingsConfigDict

app = FastAPI(title="FastAPI - Environment Configuration")


# ==========================================================
# 01. READ ENVIRONMENT VARIABLE USING os.getenv()
# ==========================================================


@app.get("/config/getenv")
def getenv_example():

    return {"app_name": os.getenv("APP_NAME")}


# Reads APP_NAME from the process environment.
# Returns None when the variable does not exist.


# ==========================================================
# 02. ENVIRONMENT VARIABLE WITH DEFAULT VALUE
# ==========================================================


@app.get("/config/default")
def default_example():

    return {"app_name": os.getenv("APP_NAME", "School API")}


# Missing APP_NAME:
# {"app_name": "School API"}


# ==========================================================
# 03. READ USING os.environ
# ==========================================================


@app.get("/config/environ")
def environ_example():

    try:

        value = os.environ["APP_NAME"]

    except KeyError:

        value = "APP_NAME is not configured"

    return {"app_name": value}


# os.environ["KEY"] raises KeyError if missing.
# os.environ.get("KEY") returns None instead.


# ==========================================================
# 04. MANUAL TYPE CONVERSION
# ==========================================================


@app.get("/config/type-conversion")
def type_conversion():

    # Demonstration of raw environment string values.

    raw_port = "8000"

    raw_debug = "false"

    return {
        "port": int(raw_port),
        "incorrect_debug": bool(raw_debug),
        "correct_debug": raw_debug.lower() == "true",
    }


# Output:
# {
#     "port": 8000,
#     "incorrect_debug": true,
#     "correct_debug": false
# }
#
# bool("false") is True because it is nonempty.


# ==========================================================
# 05. LOAD .env USING python-dotenv
# ==========================================================


def load_environment():

    load_dotenv(dotenv_path=".env", override=False)


# Normally call this during application startup,
# not repeatedly inside API endpoints.
#
# override=False preserves existing environment values.
# override=True allows dotenv values to replace them.
#
# This function is not called automatically here
# because the remaining examples use Pydantic Settings.


# ==========================================================
# 06. READ DOTENV AS DICTIONARY
# ==========================================================


@app.get("/config/dotenv")
def dotenv_example():

    values = dotenv_values(".env")

    return {"app_name": values.get("APP_NAME")}


# dotenv_values() does not modify os.environ.
# Return only approved, non-sensitive fields.


# ==========================================================
# 07. BASIC PYDANTIC SETTINGS
# ==========================================================


class BasicSettings(BaseSettings):

    app_name: str = "School API"

    debug: bool = False

    port: int = 8000


@app.get("/config/basic")
def basic_settings():

    settings = BasicSettings()

    return settings.model_dump()


# Pydantic automatically reads environment variables.
# It converts string values into declared Python types.
#
# DEBUG=false becomes Python False.


# ==========================================================
# 08. LOAD .env USING SettingsConfigDict
# ==========================================================


class DotenvSettings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "School API"

    debug: bool = False


@app.get("/config/dotenv-settings")
def dotenv_settings():

    return DotenvSettings().model_dump()


# No manual load_dotenv() call is required.


# ==========================================================
# 09. REQUIRED SETTINGS
# ==========================================================


class RequiredSettings(BaseSettings):

    database_url: str


@app.get("/config/required")
def required_settings():

    try:

        settings = RequiredSettings()

        return {"database_configured": bool(settings.database_url)}

    except ValidationError:

        return {"database_configured": False}


# DATABASE_URL must be supplied.
#
# This route catches the error for demonstration.
# Production should normally fail during startup
# when essential configuration is missing.


# ==========================================================
# 10. SETTINGS VALIDATION
# ==========================================================


class ValidatedSettings(BaseSettings):

    app_env: Literal["development", "testing", "production"] = "development"

    port: int = Field(default=8000, ge=1, le=65535)

    timeout: float = Field(default=30, gt=0, le=120)


@app.get("/config/validation")
def validated_settings():

    return ValidatedSettings().model_dump()


# Invalid PORT or TIMEOUT raises ValidationError.
# Configuration errors are server configuration
# problems, not normal request-validation errors.


# ==========================================================
# 11. ENVIRONMENT VARIABLE PREFIX
# ==========================================================


class PrefixedSettings(BaseSettings):

    model_config = SettingsConfigDict(env_prefix="SCHOOL_")

    app_name: str = "School API"

    port: int = 8000


@app.get("/config/prefix")
def prefix_settings():

    return PrefixedSettings().model_dump()


# Environment variables:
# SCHOOL_APP_NAME="School Management API"
# SCHOOL_PORT=9000


# ==========================================================
# 12. ENVIRONMENT VARIABLE ALIAS
# ==========================================================


class AliasSettings(BaseSettings):

    database_url: str = Field(
        default="sqlite:///school.db", validation_alias="DB_CONNECTION_STRING"
    )


@app.get("/config/alias")
def alias_settings():

    settings = AliasSettings()

    return {"database_configured": bool(settings.database_url)}


# Reads DB_CONNECTION_STRING instead of DATABASE_URL.
# Do not expose real database connection strings.


# ==========================================================
# 13. MULTIPLE ENVIRONMENT VARIABLE ALIASES
# ==========================================================


class MultipleAliasSettings(BaseSettings):

    app_name: str = Field(
        default="School API",
        validation_alias=AliasChoices("SCHOOL_APP_NAME", "APP_NAME"),
    )


@app.get("/config/alias-choices")
def multiple_alias_settings():

    return MultipleAliasSettings().model_dump()


# Supports alternative configuration variable names.
# AliasChoices checks the available aliases in order
# within the relevant configuration source.


# ==========================================================
# 14. CASE-SENSITIVE SETTINGS
# ==========================================================


class CaseSensitiveSettings(BaseSettings):

    model_config = SettingsConfigDict(case_sensitive=True)

    app_name: str = "School API"


@app.get("/config/case-sensitive")
def case_sensitive_settings():

    return CaseSensitiveSettings().model_dump()


# Normally expects environment variable "app_name".
# Windows OS environment variables remain
# case-insensitive.


# ==========================================================
# 15. IGNORE EXTRA DOTENV FIELDS
# ==========================================================


class IgnoreExtraSettings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "School API"


@app.get("/config/extra-ignore")
def ignore_extra_settings():

    return IgnoreExtraSettings().model_dump()


# Unrelated .env entries are ignored.
# Useful when sharing a dotenv file.


# ==========================================================
# 16. FORBID EXTRA DOTENV FIELDS
# ==========================================================


class StrictSettings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env", extra="forbid")

    app_name: str = "School API"


@app.get("/config/extra-forbid")
def forbid_extra_settings():

    try:

        return {"valid": True, "settings": StrictSettings().model_dump()}

    except ValidationError:

        return {"valid": False, "message": "Invalid configuration"}


# Unexpected dotenv fields may raise ValidationError.
# Does not reject every unrelated OS environment key.


# ==========================================================
# 17. LISTS AND DICTIONARIES
# ==========================================================


class ComplexSettings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    allowed_origins: list[str] = Field(default_factory=list)

    feature_flags: dict[str, bool] = Field(default_factory=dict)


@app.get("/config/complex")
def complex_settings():

    return ComplexSettings().model_dump()


# .env:
# ALLOWED_ORIGINS=["http://localhost:3000"]
# FEATURE_FLAGS={"attendance":true,"payments":false}
#
# Complex environment values use JSON encoding.


# ==========================================================
# 18. NESTED SETTINGS
# ==========================================================


class DatabaseSettings(BaseModel):

    host: str = "localhost"

    port: int = 5432

    name: str = "school"


class NestedSettings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env", env_nested_delimiter="__", extra="ignore"
    )

    database: DatabaseSettings = Field(default_factory=DatabaseSettings)


@app.get("/config/nested")
def nested_settings():

    settings = NestedSettings()

    return {"database_configured": bool(settings.database.host)}


# .env:
# DATABASE__HOST=localhost
# DATABASE__PORT=5432
# DATABASE__NAME=school
#
# Access: settings.database.host


# ==========================================================
# 19. SECRETSTR
# ==========================================================


class SecretSettings(BaseSettings):

    api_key: SecretStr = SecretStr("fake-learning-key")


@app.get("/config/secret")
def secret_settings():

    settings = SecretSettings()

    return {"masked_value": str(settings.api_key)}


# Output:
# {"masked_value": "**********"}
#
# SecretStr masks display, not encryption.
# Fake default is for this demonstration only.


# ==========================================================
# 20. ACCESS ORIGINAL SECRET VALUE
# ==========================================================


def prepare_external_service():

    settings = SecretSettings()

    api_key = settings.api_key.get_secret_value()

    # Pass api_key directly to an authorized SDK.
    # Never return it from an API or print it.

    return bool(api_key)


@app.get("/config/service-ready")
def service_ready():

    return {"demo_key_present": prepare_external_service()}


# Demonstrates get_secret_value().
# Does not make an actual external API call.


# ==========================================================
# 21. CONFIGURATION SOURCE PRIORITY
# ==========================================================


@app.get("/config/priority")
def settings_priority():

    settings = BasicSettings(app_name="Constructor API")

    return {"app_name": settings.app_name}


# Output:
# {"app_name": "Constructor API"}
#
# Constructor arguments normally override:
# environment > dotenv > secret files > defaults.


# ==========================================================
# 22. DISABLE DOTENV LOADING
# ==========================================================


@app.get("/config/no-dotenv")
def no_dotenv():

    settings = DotenvSettings(_env_file=None)

    return settings.model_dump()


# Disables dotenv loading for this instance.
# OS environment variables are still available.


# ==========================================================
# 23. READ MOUNTED SECRET FILES
# ==========================================================


class MountedSecretSettings(BaseSettings):

    model_config = SettingsConfigDict(secrets_dir="/run/secrets")

    api_key: SecretStr


# Example mounted file:
# /run/secrets/api_key
#
# No endpoint is registered for this example.
# Instantiate only when the deployment supplies
# the required secret source.


# ==========================================================
# 24. DEPENDENCY INJECTION WITHOUT CACHE
# ==========================================================


def get_uncached_settings() -> BasicSettings:

    return BasicSettings()


UncachedSettingsDep = Annotated[BasicSettings, Depends(get_uncached_settings)]


@app.get("/config/dependency")
def dependency_settings(settings: UncachedSettingsDep):

    return {"app_name": settings.app_name}


# Normally creates a settings object per request.


# ==========================================================
# 25. DEPENDENCY INJECTION WITH lru_cache
# ==========================================================


@lru_cache
def get_cached_settings() -> BasicSettings:

    return BasicSettings()


CachedSettingsDep = Annotated[BasicSettings, Depends(get_cached_settings)]


@app.get("/config/cached")
def cached_settings(settings: CachedSettingsDep):

    return {"app_name": settings.app_name, "debug": settings.debug}


# Reuses the cached object within one process.
# Each Uvicorn worker has its own cache.


# ==========================================================
# 26. CLEARING THE SETTINGS CACHE
# ==========================================================


def reset_settings_cache():

    get_cached_settings.cache_clear()


# Call internally when appropriate.
# The next call recreates the settings object.
#
# Do not expose unrestricted public cache-reset APIs.


# ==========================================================
# 27. PRODUCTION CONFIGURATION VALIDATION
# ==========================================================


class SafeSettings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", frozen=True)

    app_env: Literal["development", "testing", "production"] = "development"

    debug: bool = False

    @model_validator(mode="after")
    def validate_production(self):

        if self.app_env == "production" and self.debug:

            raise ValueError("Debug must be disabled in production")

        return self


@app.get("/config/safe")
def safe_settings():

    settings = SafeSettings()

    return settings.model_dump()


# frozen=True prevents ordinary field reassignment.
# It does not make nested mutable objects deeply immutable.
#
# Production with debug=True is rejected.


# ==========================================================
# 28. MULTIPLE ENVIRONMENTS
# ==========================================================


@lru_cache
def get_environment_settings() -> SafeSettings:

    environment = os.getenv("APP_ENV", "development")

    files = {"development": ".env.dev", "testing": ".env.test", "production": None}

    if environment not in files:

        raise ValueError("Invalid environment")

    return SafeSettings(app_env=environment, _env_file=files[environment])


EnvironmentSettingsDep = Annotated[SafeSettings, Depends(get_environment_settings)]


@app.get("/config/environment")
def environment_settings(settings: EnvironmentSettingsDep):

    return {"environment": settings.app_env, "debug": settings.debug}


# Development -> .env.dev
# Testing     -> .env.test
# Production  -> runtime environment variables
#
# app_env constructor argument keeps the selected
# environment consistent with the selected file.


# ==========================================================
# 29. SETTINGS DEPENDENCY OVERRIDE FOR TESTING
# ==========================================================


def test_settings_override():

    from fastapi.testclient import TestClient

    def override_settings():

        return BasicSettings(app_name="Test School API", debug=False, port=8000)

    app.dependency_overrides[get_cached_settings] = override_settings

    try:

        with TestClient(app) as client:

            response = client.get("/config/cached")

            assert response.status_code == 200

            assert response.json()["app_name"] == ("Test School API")

    finally:

        app.dependency_overrides.pop(get_cached_settings, None)


# Standalone test function.
# Overrides the dependency, not the real configuration.


# ==========================================================
# 30. AI APPLICATION CONFIGURATION
# ==========================================================


class AISettings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ai_api_key: SecretStr | None = None

    ai_model: str = "example-model"

    ai_timeout: float = Field(default=30, gt=0, le=120)

    ai_temperature: float = Field(default=0.3, ge=0, le=2)


@lru_cache
def get_ai_settings() -> AISettings:

    return AISettings()


AISettingsDep = Annotated[AISettings, Depends(get_ai_settings)]


@app.get("/config/ai")
def ai_configuration(settings: AISettingsDep):

    return {
        "model": settings.ai_model,
        "timeout": settings.ai_timeout,
        "temperature": settings.ai_temperature,
        "api_key_configured": bool(
            settings.ai_api_key and settings.ai_api_key.get_secret_value()
        ),
    }


# .env:
# AI_API_KEY=<your-private-key>
# AI_MODEL=example-model
# AI_TIMEOUT=30
# AI_TEMPERATURE=0.3
#
# No real AI request is performed.
# Model parameters depend on the actual provider.


# ==========================================================
# IMPORTANT INTERVIEW REVISION POINTS
# ==========================================================

# 1. Environment variables separate configuration from code.

# 2. Environment variable values are strings.

# 3. os.getenv() returns None for missing variables.

# 4. os.getenv() supports default values.

# 5. os.environ["KEY"] raises KeyError if missing.

# 6. bool("false") evaluates to True.

# 7. .env files contain configuration key-value pairs.

# 8. Python does not automatically load .env files.

# 9. load_dotenv() populates the process environment.

# 10. dotenv_values() returns a dictionary.

# 11. load_dotenv() preserves existing variables by default.

# 12. BaseSettings comes from pydantic_settings in v2.

# 13. BaseSettings provides automatic type conversion.

# 14. Missing required settings raise ValidationError.

# 15. Field() validates configuration constraints.

# 16. SettingsConfigDict configures settings sources.

# 17. env_file specifies a dotenv file.

# 18. env_prefix prevents configuration naming conflicts.

# 19. validation_alias maps an alternative variable name.

# 20. AliasChoices supports multiple alternative names.

# 21. Environment lookup is normally case-insensitive.

# 22. extra="ignore" ignores unrelated dotenv entries.

# 23. Complex environment values can use JSON.

# 24. env_nested_delimiter supports nested settings.

# 25. Constructor arguments normally have highest priority.

# 26. OS environment variables override dotenv values.

# 27. SecretStr masks sensitive values by default.

# 28. SecretStr does not encrypt secrets.

# 29. get_secret_value() returns the original secret.

# 30. Never commit real credentials to GitHub.

# 31. Commit .env.example with safe placeholders.

# 32. Rotate credentials accidentally committed to Git.

# 33. lru_cache caches settings across requests.

# 34. FastAPI dependency caching is request-scoped.

# 35. Each worker process has its own settings cache.

# 36. cache_clear() invalidates the function cache.

# 37. Dependency overrides simplify testing.

# 38. _env_file=None disables dotenv loading.

# 39. Validate production configuration during startup.

# 40. Do not return the entire production settings object.

# 41. Production secrets can come from secret managers.

# 42. Environment variables do not automatically reload.

# 43. A settings port does not configure Uvicorn by itself.

# 44. Keep application configuration in a dedicated module.

# 45. Use explicit public fields in configuration endpoints.
