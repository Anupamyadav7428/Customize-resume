from fastapi import FastAPI

from app.api.routes import resume
from app.core.config import settings
from app.core.exception_handler import register_exception_handler


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0"
)

register_exception_handler(app)
app.include_router(resume.router)


@app.get("/")
def health_check():
    return {
        "success": True,
        "message": "AI Resume Builder API is running"
    }
