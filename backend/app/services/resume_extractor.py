
from langchain_core.prompts import ChatPromptTemplate

from app.core.llm import llm
from app.core.exceptions import AppException
from app.schemas.resume import ResumeProfile


RESUME_EXTRACTION_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert resume information extraction system.

        Extract information from the supplied resume and return
        it strictly according to the provided Pydantic schema.

        IMPORTANT RULES:

        1. Extract only facts explicitly present in the resume.
        2. Never invent skills, experience, projects, achievements,
           dates, qualifications, or contact information.
        3. Preserve company names, job titles, project names,
           and institution names accurately.
        4. Keep internships, full-time jobs, part-time jobs,
           and contract roles separate.
        5. Extract technical skills explicitly mentioned.
        6. Preserve date ranges as written in the resume.
        7. Do not infer missing dates or qualifications.
        8. Separate responsibilities from measurable achievements.
        9. Do not calculate total experience or timeline gaps.
           These will be calculated separately using Python.
        10. Use empty lists for missing list information.
        11. Use null for missing optional information.
        12. Do not confuse the candidate's contact information
            with recruiter or employer contact information.
        13. Do not treat job description requirements as resume facts.

        Return complete and accurate structured information.
        """
    ),
    (
        "human",
        """
        Extract structured information from this resume.

        Resume content:

        {resume_text}
        """
    )
])


class ResumeExtractor:

    def __init__(self):
        self.structured_llm = llm.with_structured_output(
            ResumeProfile
        )

        self.chain = (
            RESUME_EXTRACTION_PROMPT
            | self.structured_llm
        )

    def extract(self, resume_text: str) -> ResumeProfile:

        if not isinstance(resume_text, str) or not resume_text.strip():
            raise AppException(
                message="Resume text cannot be empty",
                status_code=422
            )

        try:
            result = self.chain.invoke({
                "resume_text": resume_text.strip()
            })

            if not isinstance(result, ResumeProfile):
                raise AppException(
                    message="Invalid structured resume response",
                    status_code=502
                )

            return result

        except AppException:
            raise

        except Exception as exc:
            raise AppException(
                message="Failed to extract structured resume data",
                status_code=502
            ) from exc
