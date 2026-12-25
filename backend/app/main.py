import logging
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from .routers import users, complaints, resolutions,auth,student_acc,subadmin_acc,complaint_limits,student_dashboard,password_reset
from .routers import categories, user_management, dashboard
from .routers import analytics, reports, notifications

load_dotenv()

# The API docs page (/docs) is handy while building. Set SHOW_API_DOCS=false in .env on the real server.
SHOW_API_DOCS = os.getenv("SHOW_API_DOCS", "true").lower() == "true"

# Only these addresses may call the API from a browser. On the real server, set
# FRONTEND_ORIGINS in .env to the portal's address, for example https://complaints.uet.edu.pk
FRONTEND_ORIGINS = [
    origin.strip()
    for origin in os.getenv("FRONTEND_ORIGINS", "http://127.0.0.1:5500,http://localhost:5500").split(",")
    if origin.strip()
]

# Member 5: make the notifications table if it is not there yet, so nobody has to run SQL by hand
try:
    notifications.create_notifications_table()
except OperationalError:
    logging.getLogger("uvicorn.error").warning("Could not check the notifications table: the database is not available.")

app = FastAPI(
    title="Student Complaint Management API",
    description="Beginner-friendly FastAPI backend for the student complaint system.",
    version="1.2.0",
    docs_url="/docs" if SHOW_API_DOCS else None,
    redoc_url="/redoc" if SHOW_API_DOCS else None,
    openapi_url="/openapi.json" if SHOW_API_DOCS else None,
)


# when MySQL is stopped or unreachable, say so clearly instead of a bare "Internal Server Error"
@app.exception_handler(OperationalError)
def database_unavailable(request: Request, exc: OperationalError):
    logging.getLogger("uvicorn.error").error("Database error: %s", exc)
    return JSONResponse(
        status_code=503,
        content={"detail": "The database is not available right now. Please try again in a minute."},
    )


# basic safety headers on every answer from the API
@app.middleware("http")
async def safety_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


# added last, so it runs first: every answer, also an error, carries the CORS header
app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router, prefix="/api")
app.include_router(complaints.router, prefix="/api")
app.include_router(resolutions.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(student_acc.router, prefix="/api")
app.include_router(subadmin_acc.router, prefix="/api")
app.include_router(complaint_limits.router, prefix="/api")
app.include_router(student_dashboard.router, prefix="/api")
app.include_router(password_reset.router, prefix="/api")
app.include_router(categories.router, prefix="/api")
app.include_router(user_management.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(reports.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")


@app.get("/")
def home():
    return {"message": "Complaint Management API is running", "docs": "/docs" if SHOW_API_DOCS else "off"}