from langchain_core.prompts import ChatPromptTemplate
from app.services.resume_loader import ResumeLoader
resume_text=ResumeLoader.load().extracted_text

prompt=ChatPromptTemplate.from_messages([
     (
        "system",
        """
        You are an expert resume information extraction system.

        Your task is to extract factual information from the
        provided resume and return it according to the given schema.

        Rules:
        1. Extract only information explicitly available in the resume.
        2. Never invent skills, experience, projects, achievements,
           dates, qualifications, or contact details.
        3. Preserve original company names, job titles, and project names.
        4. Keep work experience and internships as separate entries.
        5. Classify experience types accurately.
        6. Preserve dates as written in the resume.
        7. Extract technical skills explicitly mentioned.
        8. Do not infer missing education dates.
        9. If information is unavailable, leave it empty or null.
        10. Keep responsibilities and achievements specific.
        11. Do not calculate experience gaps or total experience
            unless they can be determined reliably from explicit dates.
        """
    ),
    (
        "human",
        """
        Extract structured information from the following resume:

        {resume_text}
        """
    )
])



