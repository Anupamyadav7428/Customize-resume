from fastapi import FastAPI
from app.core.exception_handler import register_exception_handler
from app.services.resume_loader import ResumeLoader
from app.api.routes import resume


app=FastAPI(
    title="AI Resume Builder",
    version="1.0.0"
)

register_exception_handler(app)

app.include_router(resume.router)

@app.get('/')
def run():
    return "App is running"
