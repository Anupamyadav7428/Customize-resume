from pathlib import Path
from typing import Any

from app.core.exceptions import AppException
from app.services.experience_calculator import ExperienceCalculator
from app.services.resume_extractor import ResumeExtractor
from app.services.resume_loader import ResumeLoader


class ResumePipeline:

    def __init__(self):
        self.resume_extractor = ResumeExtractor()

    def run(self, file_path: Path) -> dict[str, Any]:
        try:
            # Step 1: Extract the complete text from the PDF.
            resume_data = ResumeLoader.load(file_path)

            # Step 2: Convert the extracted text into validated Pydantic data.
            resume_profile = self.resume_extractor.extract(
                resume_data["extracted_text"]
            )

            # Step 3: Calculate professional and internship experience
            # deterministically from the extracted date ranges.
            resume_profile = ExperienceCalculator.calculate(resume_profile)

            return {
                "total_pages": resume_data["total_pages"],
                "resume_profile": resume_profile
            }

        except AppException:
            raise

        except Exception as exc:
            raise AppException(
                message="Resume processing failed",
                status_code=500
            ) from exc
