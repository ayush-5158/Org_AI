from fastapi import FastAPI

from app.routers.auth import router as auth_router
from app.routers.organization import router as org_router
from app.routers.project import router as project_router
from app.routers.task import router as task_router


app = FastAPI(
    title="OrgAI",
    description="AI Powered Workspace Management System",
    version="1.0.0"
)
app.include_router(auth_router)
app.include_router(org_router)
app.include_router(project_router)
app.include_router(task_router)



@app.get("/")
def home():
    return {"message": "Welcome to OrgAI"}