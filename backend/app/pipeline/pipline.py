from app.llm import llm
from app.schemas.resume import ResumeProfile
from app.services.resume_extractor import prompt
from app.services.resume_loader import ResumeLoader
class ResumeExtractor:

    def __init__(self):
        self.structured_llm = llm.with_structured_output(
            ResumeProfile
        )

        self.chain = (
            prompt
            | self.structured_llm
        )

    def extract(self, resume_text: str) -> ResumeProfile:

        if not resume_text or not resume_text.strip():
            raise ValueError("Resume text cannot be empty")

        return self.chain.invoke({
            "resume_text": resume_text
        })
