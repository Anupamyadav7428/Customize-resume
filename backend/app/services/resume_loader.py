from langchain_community.document_loaders import PyMuPDFLoader
from pathlib import Path
from app.core.exceptions import AppException

class ResumeLoader:
    @staticmethod
    def load(file_path: Path):
        if not file_path.exists():
            raise AppException(
                message="Resume file not found",
                status_code=404
            )
        try:
            loader=PyMuPDFLoader(str(file_path))
            documents=loader.load()
            if not documents:
                raise AppException(
                    message="Unable to extract content from resume",
                    status_code=422
                )
            pages=[]
            for document in documents:
                pages.append(document.page_content)
            
            text='\n\n'.join(pages).strip()
            if not text:
                raise AppException(
                    message="file is empty",
                    status_code=422
                )
            return {
                "documents": documents,
                "extracted_text": text,
                "total_pages": len(documents) 
            }
        except AppException:
            raise

        except Exception as exc:
            raise AppException(
                message="Failed to load resume",
                status_code=500
            ) from exc



