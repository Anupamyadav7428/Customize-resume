import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, status

from app.core.exceptions import AppException
from app.services.resume_loader import ResumeLoader


router = APIRouter(
    prefix="/resume",
    tags=["Resume"]
)

UPLOAD_DIR = Path("uploads/resumes")

MAX_FILE_SIZE = 5 * 1024 * 1024


@router.post(
    "/upload",
    status_code=status.HTTP_201_CREATED
)
async def upload_resume(
    file: UploadFile = File(...)
):

    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise AppException(
            message="Only PDF files are supported",
            status_code=400
        )

    if file.content_type != "application/pdf":
        raise AppException(
            message="Invalid file content type",
            status_code=400
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise AppException(
            message="Uploaded file is empty",
            status_code=400
        )

    if len(content) > MAX_FILE_SIZE:
        raise AppException(
            message="File size exceeds 5 MB limit",
            status_code=413
        )

    if not content.startswith(b"%PDF-"):
        raise AppException(
            message="Invalid PDF file",
            status_code=400
        )

    resume_id = str(uuid.uuid4())

    file_path = UPLOAD_DIR / f"{resume_id}.pdf"

    try:
        UPLOAD_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path.write_bytes(content)

        resume_data = ResumeLoader.load(file_path)

        return {
            "success": True,
            "message": "Resume uploaded successfully",
            "data": {
                "resume_id": resume_id,
                "filename": file.filename,
                "total_pages": resume_data["total_pages"],
                "extracted_text": resume_data["extracted_text"]
            }
        }

    except AppException:
        file_path.unlink(missing_ok=True)
        raise

    except Exception as exc:
        file_path.unlink(missing_ok=True)

        raise AppException(
            message="Resume upload failed",
            status_code=500
        ) from exc

    finally:
        await file.close()