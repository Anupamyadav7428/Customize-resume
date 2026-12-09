from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field


class Experience(BaseModel):
    experience_type: Literal[
        "full_time", "internship", "part_time", "contract", "other"
    ] = Field(
        default="other",
        description="Employment category. Use only what the resume supports."
    )
    company: Optional[str] = Field(
        default=None,
        description="Exact employer or organization name."
    )
    role: Optional[str] = Field(
        default=None,
        description="Job title, position, or internship role."
    )
    duration: Optional[str] = Field(
        default=None,
        description="Exact date range as written, preserving words such as Present."
    )
    responsibilities: list[str] = Field(
        default_factory=list,
        description="Specific duties personally performed."
    )
    achievements: list[str] = Field(
        default_factory=list,
        description="Measurable results or accomplishments explicitly supported by the resume."
    )


class Project(BaseModel):
    name: Optional[str] = Field(
        default=None,
        description="Project title or product name."
    )
    description: Optional[str] = Field(
        default=None,
        description="Project purpose and candidate contribution."
    )
    technologies: list[str] = Field(
        default_factory=list,
        description="Technologies explicitly used in the project."
    )
    outcomes: list[str] = Field(
        default_factory=list,
        description="Demonstrable project results; do not invent metrics."
    )


class Education(BaseModel):
    degree: Optional[str] = Field(default=None)
    field_of_study: Optional[str] = Field(default=None)
    institution: Optional[str] = Field(default=None)
    institution_address: Optional[str] = Field(default=None)
    start_year: Optional[str] = Field(default=None)
    end_year: Optional[str] = Field(default=None)
    graduation_year: Optional[str] = Field(default=None)
    grade: Optional[str] = Field(default=None)


class TimelineGap(BaseModel):
    previous_item: Optional[str] = Field(default=None)
    next_item: Optional[str] = Field(default=None)
    from_period: str = Field(
        description="End of preceding period, formatted YYYY-MM."
    )
    to_period: str = Field(
        description="Start of following period, formatted YYYY-MM."
    )
    gap_months: int = Field(
        description="Whole calendar months between the two periods."
    )
    gap_label: str = Field(
        description="Human-readable duration, e.g. 3 years 2 months."
    )


class ContactDetails(BaseModel):
    name: Optional[str] = Field(default=None)
    email: Optional[EmailStr] = Field(default=None)
    phone: Optional[str] = Field(default=None)
    linkedin: Optional[str] = Field(default=None)
    github: Optional[str] = Field(default=None)
    portfolio: Optional[str] = Field(default=None)


class ResumeProfile(BaseModel):
    """Factual information extracted from a candidate resume."""

    contact: ContactDetails = Field(default_factory=ContactDetails)
    professional_summary: Optional[str] = Field(default=None)
    skills: list[str] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)

    # These are populated by deterministic Python processing later.
    total_experience_months: Optional[int] = Field(
        default=None,
        description="Calculated professional experience in months, excluding internships."
    )
    total_experience_label: Optional[str] = Field(
        default=None,
        description="Human-readable professional experience, excluding internships."
    )
    internship_experience_months: Optional[int] = Field(
        default=None,
        description="Calculated internship experience in months, reported separately."
    )
    internship_experience_label: Optional[str] = Field(
        default=None,
        description="Human-readable internship experience, reported separately."
    )
    experience_gaps: list[TimelineGap] = Field(default_factory=list)

    projects: list[Project] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    education_gaps: list[TimelineGap] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)


class JobDescriptionProfile(BaseModel):
    """Normalized requirements extracted from a job description."""

    company_name: Optional[str] = Field(default=None)
    job_title: Optional[str] = Field(default=None)
    location: Optional[str] = Field(default=None)
    employment_type: Optional[str] = Field(default=None)
    seniority: Optional[str] = Field(default=None)
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    qualifications: list[str] = Field(default_factory=list)
    company_context: Optional[str] = Field(default=None)
    recipient_name: Optional[str] = Field(default=None)
    recipient_email: Optional[EmailStr] = Field(default=None)
