

from fastapi import Request
from app.core.exceptions import AppException
from fastapi.responses import JSONResponse
from fastapi import FastAPI



async def exception_handler(request: Request, exc: Exception):
    if isinstance(exc, AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "message": exc.message
            }
        )
    return JSONResponse(
        status_code=500,
        content={
            "success" : False,
            "message": "Internal Server Error"
        }
    )



def register_exception_handler(app: FastAPI):
    app.add_exception_handler(Exception, exception_handler)


