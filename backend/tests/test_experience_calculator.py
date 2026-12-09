import unittest
from datetime import date

from app.schemas.resume import Experience, ResumeProfile
from app.services.experience_calculator import ExperienceCalculator


class ExperienceCalculatorTests(unittest.TestCase):

    def test_calculates_professional_and_internship_periods_separately(self):
        profile = ResumeProfile(
            experience=[
                Experience(
                    experience_type="full_time",
                    duration="Jan 2023 - Dec 2024",
                ),
                Experience(
                    experience_type="internship",
                    duration="Jan 2022 - Jun 2022",
                ),
            ]
        )

        result = ExperienceCalculator.calculate(
            profile,
            as_of=date(2026, 12, 9),
        )

        self.assertEqual(result.total_experience_months, 24)
        self.assertEqual(result.total_experience_label, "2 years")
        self.assertEqual(result.internship_experience_months, 6)
        self.assertEqual(result.internship_experience_label, "6 months")

    def test_counts_overlapping_jobs_only_once(self):
        profile = ResumeProfile(
            experience=[
                Experience(
                    experience_type="full_time",
                    duration="Jan 2023 - Dec 2023",
                ),
                Experience(
                    experience_type="contract",
                    duration="Jul 2023 - Jun 2024",
                ),
            ]
        )

        result = ExperienceCalculator.calculate(
            profile,
            as_of=date(2026, 12, 9),
        )

        self.assertEqual(result.total_experience_months, 18)

    def test_supports_present_and_year_only_ranges(self):
        profile = ResumeProfile(
            experience=[
                Experience(
                    experience_type="full_time",
                    duration="Jan 2025 - Present",
                ),
                Experience(
                    experience_type="contract",
                    duration="2022 - 2023",
                ),
            ]
        )

        result = ExperienceCalculator.calculate(
            profile,
            as_of=date(2026, 12, 9),
        )

        # Jan 2025-Dec 2026 (24 months) plus Jan 2022-Dec 2023 (24 months).
        self.assertEqual(result.total_experience_months, 48)
        self.assertEqual(result.total_experience_label, "4 years")

    def test_ignores_unparseable_or_incomplete_ranges(self):
        profile = ResumeProfile(
            experience=[
                Experience(
                    experience_type="full_time",
                    duration="2023",
                ),
                Experience(
                    experience_type="contract",
                    duration=None,
                ),
            ]
        )

        result = ExperienceCalculator.calculate(
            profile,
            as_of=date(2026, 12, 9),
        )

        self.assertEqual(result.total_experience_months, 0)
        self.assertEqual(result.total_experience_label, "0 months")


if __name__ == "__main__":
    unittest.main()
