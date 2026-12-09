from pathlib import Path
from typing import Any

from langchain_community.document_loaders import PyMuPDFLoader

from app.core.exceptions import AppException


class ResumeLoader:

    @staticmethod
    def load(file_path: Path) -> dict[str, Any]:
        if not file_path.exists() or not file_path.is_file():
            raise AppException(
                message="Resume file not found",
                status_code=404
            )

        try:
            documents = PyMuPDFLoader(str(file_path)).load()

            if not documents:
                raise AppException(
                    message="Unable to extract content from resume",
                    status_code=422
                )

            extracted_text = "\n\n".join(
                document.page_content for document in documents
            ).strip()

            if not extracted_text:
                raise AppException(
                    message="No readable text found in the PDF. The file may be scanned or image-only.",
                    status_code=422
                )

            return {
                "documents": documents,
                "extracted_text": extracted_text,
                "total_pages": len(documents)
            }

        except AppException:
            raise

        except Exception as exc:
            raise AppException(
                message="Failed to read the uploaded PDF",
                status_code=422
            ) from exc
