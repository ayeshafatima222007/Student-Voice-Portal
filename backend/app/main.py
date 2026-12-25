from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import users, complaints, resolutions,auth,student_acc,subadmin_acc,complaint_limits,student_dashboard,password_reset
from .routers import categories, user_management, dashboard

app = FastAPI(
    title="Student Complaint Management API",
    description="Beginner-friendly FastAPI backend for the student complaint system.",
    version="1.2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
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


@app.get("/")
def home():
    return {"message": "Complaint Management API is running", "docs": "/docs"}