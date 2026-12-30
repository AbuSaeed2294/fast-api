import asyncio
import logging

from contextlib import asynccontextmanager, AsyncExitStack

from typing import Annotated

import httpx

from fastapi import FastAPI, Request, Depends

from pydantic import BaseModel, Field

# ==================================================
# 1. LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# ==================================================
# 2. SIMULATED MACHINE LEARNING MODEL
# ==================================================


class StudentPredictionModel:

    def __init__(self):

        logger.info("Student prediction model loaded")

        self.version = "1.0.0"

    def predict(self, attendance: float, study_hours: float):

        # Simple weighted rule for demonstration.
        # This is not a trained ML model.

        score = attendance / 100 * 0.7 + min(study_hours / 5, 1) * 0.3

        return {
            "prediction": ("Pass" if score >= 0.6 else "At risk"),
            "score": round(score, 3),
        }

    def close(self):

        logger.info("Student prediction model closed")


# ==================================================
# 3. APPLICATION LIFESPAN
# ==================================================


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Everything before yield is startup code.

    logger.info("Application startup started")

    async with AsyncExitStack() as stack:

        # ------------------------------------------
        # A. Initialize application configuration
        # ------------------------------------------

        app.state.school_config = {
            "name": "Dubai International School",
            "max_grade": 12,
            "academic_year": 2026,
        }

        # ------------------------------------------
        # B. Initialize shared student data
        # ------------------------------------------

        app.state.students = [
            {"id": 1, "name": "Ahmed", "grade": 8},
            {"id": 2, "name": "Sara", "grade": 9},
        ]

        # ------------------------------------------
        # C. Simulate resource loading
        # ------------------------------------------

        # Simulate a slow initialization operation.
        await asyncio.sleep(1)

        app.state.model = StudentPredictionModel()

        # Register synchronous cleanup.
        stack.callback(app.state.model.close)

        # ------------------------------------------
        # D. Initialize a shared HTTP client
        # ------------------------------------------

        app.state.http_client = await stack.enter_async_context(
            httpx.AsyncClient(timeout=10.0)
        )

        # The client can now be reused by all routes.
        # AsyncExitStack will close it automatically.

        app.state.ready = True

        logger.info("Application startup completed")

        try:

            # --------------------------------------
            # E. Application processes requests
            # --------------------------------------

            yield

        finally:

            # --------------------------------------
            # F. Application shutdown
            # --------------------------------------

            app.state.ready = False

            logger.info("Application shutting down")

    # AsyncExitStack has now closed the HTTP client
    # and called the model's close() method.

    logger.info("Application shutdown completed")


# ==================================================
# 4. REGISTER LIFESPAN WITH FASTAPI
# ==================================================

app = FastAPI(title="School Management System", version="1.0.0", lifespan=lifespan)


# ==================================================
# 5. BASIC ENDPOINT
# ==================================================


@app.get("/", tags=["General"])
def home():

    return {"message": "School Management API"}


# GET /
# Output:
# {"message": "School Management API"}


# ==================================================
# 6. ACCESS APP.STATE DIRECTLY
# ==================================================


@app.get("/school", tags=["School"])
def get_school():

    # Access the shared application configuration.

    return app.state.school_config


# GET /school
# Output:
# {
#     "name": "Dubai International School",
#     "max_grade": 12,
#     "academic_year": 2026
# }


# ==================================================
# 7. ACCESS APP.STATE USING REQUEST
# ==================================================


@app.get("/school/config", tags=["School"])
def get_school_config(request: Request):

    # Request gives us access to the current app.

    return request.app.state.school_config


# GET /school/config
# Output:
# {
#     "name": "Dubai International School",
#     "max_grade": 12,
#     "academic_year": 2026
# }


# ==================================================
# 8. ACCESS SHARED STUDENT DATA
# ==================================================


@app.get("/students", tags=["Students"])
def get_students(request: Request):

    return request.app.state.students


# GET /students
# Output:
# [
#     {"id": 1, "name": "Ahmed", "grade": 8},
#     {"id": 2, "name": "Sara", "grade": 9}
# ]


# ==================================================
# 9. DEPENDENCY INJECTION WITH APP.STATE
# ==================================================


def get_config_dependency(request: Request):

    return request.app.state.school_config


@app.get("/school/settings", tags=["School"])
def get_school_settings(config: Annotated[dict, Depends(get_config_dependency)]):

    return {"school_name": config["name"], "max_grade": config["max_grade"]}


# GET /school/settings
# Output:
# {
#     "school_name": "Dubai International School",
#     "max_grade": 12
# }


# ==================================================
# 10. AI/ML REQUEST AND RESPONSE MODELS
# ==================================================


class PredictionInput(BaseModel):

    attendance: float = Field(
        ge=0, le=100, description="Student attendance percentage", examples=[85]
    )

    study_hours: float = Field(
        ge=0, le=24, description="Daily study hours", examples=[3]
    )


class PredictionOutput(BaseModel):

    prediction: str

    score: float = Field(ge=0, le=1)


# ==================================================
# 11. MODEL DEPENDENCY
# ==================================================


def get_prediction_model(request: Request) -> StudentPredictionModel:

    # Retrieve the existing model.
    # Do not load a new model for every request.

    return request.app.state.model


# ==================================================
# 12. AI/ML PREDICTION ENDPOINT
# ==================================================


@app.post(
    "/predict",
    tags=["AI/ML"],
    response_model=PredictionOutput,
    summary="Predict student performance",
)
def predict_student_performance(
    data: PredictionInput,
    model: Annotated[StudentPredictionModel, Depends(get_prediction_model)],
):

    return model.predict(attendance=data.attendance, study_hours=data.study_hours)


# POST /predict
#
# Request:
# {
#     "attendance": 85,
#     "study_hours": 3
# }
#
# Output:
# {
#     "prediction": "Pass",
#     "score": 0.775
# }


# ==================================================
# 13. GET MODEL INFORMATION
# ==================================================


@app.get("/model/info", tags=["AI/ML"])
def get_model_info(
    model: Annotated[StudentPredictionModel, Depends(get_prediction_model)],
):

    return {
        "model_name": "Student Prediction Model",
        "version": model.version,
        "loaded": True,
        "type": "Rule-based demonstration",
    }


# GET /model/info
# Output:
# {
#     "model_name": "Student Prediction Model",
#     "version": "1.0.0",
#     "loaded": true,
#     "type": "Rule-based demonstration"
# }


# ==================================================
# 14. SHARED HTTP CLIENT
# ==================================================


def get_http_client(request: Request) -> httpx.AsyncClient:

    return request.app.state.http_client


@app.get("/client/info", tags=["General"])
async def get_client_info(
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
):

    # In a real project, reuse this client to call
    # external services:
    #
    # response = await client.get("https://...")
    #
    # No external network request is needed here.

    return {
        "client_initialized": True,
        "client_closed": client.is_closed,
        "timeout_seconds": client.timeout.read,
    }


# GET /client/info
# Output:
# {
#     "client_initialized": true,
#     "client_closed": false,
#     "timeout_seconds": 10.0
# }


# ==================================================
# 15. LIVENESS HEALTH CHECK
# ==================================================


@app.get("/health/live", tags=["Health"])
def liveness():

    # Is the application responding?

    return {"status": "alive"}


# GET /health/live
# Output:
# {"status": "alive"}


# ==================================================
# 16. READINESS HEALTH CHECK
# ==================================================


@app.get("/health/ready", tags=["Health"])
def readiness(request: Request):

    from fastapi import HTTPException

    # Are the required application resources ready?

    if not getattr(request.app.state, "ready", False):

        raise HTTPException(status_code=503, detail="Application is not ready")

    return {
        "status": "ready",
        "model_loaded": hasattr(request.app.state, "model"),
        "http_client_available": (not request.app.state.http_client.is_closed),
    }


# GET /health/ready
# Output:
# {
#     "status": "ready",
#     "model_loaded": true,
#     "http_client_available": true
# }


# ==================================================
# 17. TESTING LIFESPAN EVENTS
# ==================================================


def test_lifespan():

    from fastapi.testclient import TestClient

    # Entering the context triggers startup.

    with TestClient(app) as client:

        assert app.state.ready is True

        response = client.get("/school/config")

        assert response.status_code == 200

        assert response.json()["max_grade"] == 12

        prediction = client.post("/predict", json={"attendance": 85, "study_hours": 3})

        assert prediction.status_code == 200

        assert prediction.json()["prediction"] == "Pass"

        assert prediction.json()["score"] == 0.775

    # Exiting the context triggers shutdown.

    assert app.state.ready is False

    assert app.state.http_client.is_closed is True
