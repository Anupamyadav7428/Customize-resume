import uuid
from pathlib import Path

from fastapi import APIRouter, File, UploadFile, status
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.exceptions import AppException
from app.pipeline.pipeline import ResumePipeline


router = APIRouter(
    prefix="/resume",
    tags=["Resume"]
)

UPLOAD_DIR = Path(settings.UPLOAD_DIR) / "resumes"
MAX_FILE_SIZE = 5 * 1024 * 1024

# The pipeline is initialized once and reused between requests.
resume_pipeline = ResumePipeline()


@router.post(
    "/upload",
    status_code=status.HTTP_201_CREATED
)
async def upload_resume(
    file: UploadFile = File(...)
):
    file_path: Path | None = None

    try:
        if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
            raise AppException(
                message="Only PDF files are supported",
                status_code=400
            )

        # Read at most one byte beyond the configured limit.
        content = await file.read(MAX_FILE_SIZE + 1)

        if not content:
            raise AppException(
                message="Uploaded file is empty",
                status_code=400
            )

        if len(content) > MAX_FILE_SIZE:
            raise AppException(
                message="File size exceeds the 5 MB limit",
                status_code=413
            )

        # MIME type is supplied by the client and is not trusted.
        # Check the PDF signature, then let PyMuPDF validate the document.
        if not content.startswith(b"%PDF-"):
            raise AppException(
                message="Invalid PDF file",
                status_code=400
            )

        resume_id = str(uuid.uuid4())
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        file_path = UPLOAD_DIR / f"{resume_id}.pdf"

        await run_in_threadpool(file_path.write_bytes, content)

        # PDF parsing and the synchronous LLM request must not block
        # the asynchronous event loop.
        pipeline_result = await run_in_threadpool(
            resume_pipeline.run,
            file_path
        )

        return {
            "success": True,
            "message": "Resume uploaded and processed successfully",
            "data": {
                "resume_id": resume_id,
                "filename": Path(file.filename).name,
                "total_pages": pipeline_result["total_pages"],
                "resume_profile": pipeline_result[
                    "resume_profile"
                ].model_dump(mode="json")
            }
        }

    except AppException:
        if file_path is not None:
            file_path.unlink(missing_ok=True)
        raise

    except Exception as exc:
        if file_path is not None:
            file_path.unlink(missing_ok=True)

        raise AppException(
            message="Resume upload and processing failed",
            status_code=500
        ) from exc

    finally:
        await file.close()
