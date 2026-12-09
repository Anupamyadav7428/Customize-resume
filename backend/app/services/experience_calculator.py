import re
from datetime import date
from typing import Iterable

from app.schemas.resume import ResumeProfile


_MONTH_NAMES = (
    "January|February|March|April|May|June|July|August|September|October|November|December|"
    "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec"
)

_DATE_TOKEN_RE = re.compile(
    rf"(?<![A-Za-z])(?:{_MONTH_NAMES})\.?[,]?\s+\d{{4}}(?!\d)"
    rf"|(?<!\d)\d{{1,2}}[/-]\d{{4}}(?!\d)"
    rf"|(?<!\d)\d{{4}}[/-]\d{{1,2}}(?!\d)"
    rf"|(?<!\d)\d{{4}}(?!\d)"
    rf"|(?<![A-Za-z])(?:present|current|now)(?![A-Za-z])",
    re.IGNORECASE,
)

_MONTH_LOOKUP = {
    name.lower(): number
    for number, names in enumerate(
        (
            ("january", "jan"),
            ("february", "feb"),
            ("march", "mar"),
            ("april", "apr"),
            ("may",),
            ("june", "jun"),
            ("july", "jul"),
            ("august", "aug"),
            ("september", "sep", "sept"),
            ("october", "oct"),
            ("november", "nov"),
            ("december", "dec"),
        ),
        start=1,
    )
    for name in names
}


def _parse_date_token(token: str, as_of: date) -> tuple[int, int] | None:
    value = token.strip().lower().replace(".", "").replace(",", "")

    if value in {"present", "current", "now"}:
        return as_of.year, as_of.month

    month_match = re.fullmatch(r"([a-z]+)\s+(\d{4})", value)
    if month_match:
        month = _MONTH_LOOKUP.get(month_match.group(1))
        return (int(month_match.group(2)), month) if month else None

    numeric_match = re.fullmatch(r"(\d{1,2})[/-](\d{4})", value)
    if numeric_match:
        month, year = map(int, numeric_match.groups())
        return (year, month) if 1 <= month <= 12 else None

    year_month_match = re.fullmatch(r"(\d{4})[/-](\d{1,2})", value)
    if year_month_match:
        year, month = map(int, year_month_match.groups())
        return (year, month) if 1 <= month <= 12 else None

    if re.fullmatch(r"\d{4}", value):
        # A year-only range is treated as calendar years.
        return int(value), 1

    return None


def _parse_interval(duration: str | None, as_of: date) -> tuple[int, int] | None:
    if not duration:
        return None

    tokens = [match.group(0) for match in _DATE_TOKEN_RE.finditer(duration)]
    if len(tokens) < 2:
        return None

    start = _parse_date_token(tokens[0], as_of)
    end = _parse_date_token(tokens[1], as_of)

    # For a year-only end date, include the full calendar year.
    if end is not None and re.fullmatch(r"\\d{4}", tokens[1]):
        end = (end[0], 12)

    if start is None or end is None:
        return None

    start_index = start[0] * 12 + start[1] - 1
    end_index = end[0] * 12 + end[1] - 1

    if end_index < start_index:
        return None

    return start_index, end_index


def _merged_month_count(intervals: Iterable[tuple[int, int]]) -> int:
    ordered = sorted(intervals)
    if not ordered:
        return 0

    total = 0
    current_start, current_end = ordered[0]

    for start, end in ordered[1:]:
        if start <= current_end + 1:
            current_end = max(current_end, end)
        else:
            total += current_end - current_start + 1
            current_start, current_end = start, end

    return total + current_end - current_start + 1


def _format_months(months: int) -> str:
    years, remaining_months = divmod(months, 12)
    parts = []

    if years:
        parts.append(f"{years} year{'s' if years != 1 else ''}")
    if remaining_months:
        parts.append(
            f"{remaining_months} month{'s' if remaining_months != 1 else ''}"
        )

    return " ".join(parts) if parts else "0 months"


class ExperienceCalculator:
    """Calculate experience from explicit month/year ranges in resume entries.

    Internship periods are reported separately and are not added to
    professional experience. Overlapping periods are counted only once.
    """

    @staticmethod
    def calculate(
        profile: ResumeProfile,
        as_of: date | None = None,
    ) -> ResumeProfile:
        reference_date = as_of or date.today()
        professional_intervals = []
        internship_intervals = []

        for item in profile.experience:
            interval = _parse_interval(item.duration, reference_date)
            if interval is None:
                continue

            if item.experience_type == "internship":
                internship_intervals.append(interval)
            else:
                professional_intervals.append(interval)

        professional_months = _merged_month_count(professional_intervals)
        internship_months = _merged_month_count(internship_intervals)

        profile.total_experience_months = professional_months
        profile.total_experience_label = _format_months(professional_months)
        profile.internship_experience_months = internship_months
        profile.internship_experience_label = _format_months(internship_months)

        return profile
