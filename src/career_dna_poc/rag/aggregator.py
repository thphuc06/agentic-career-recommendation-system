"""
Aggregator - Aggregate retrieved job postings into market statistics.

Takes raw search results and computes:
- Job count (demand)
- Salary statistics (min, max, avg)
- Top locations
- Top skills (technical + soft)
- Experience requirements distribution
"""

import ast
import logging
import re
from collections import Counter

logger = logging.getLogger(__name__)


def _clean_skill_string(raw: str) -> list[str]:
    """
    Parse skill strings from various formats:
    - "['Java', 'Python', 'Docker']" → ['Java', 'Python', 'Docker']
    - "Java, Python, Docker" → ['Java', 'Python', 'Docker']
    - "'Java'" → ['Java']
    """
    if not raw or not raw.strip():
        return []

    raw = raw.strip()

    # Try parsing as Python list literal
    if raw.startswith("[") or raw.startswith("'"):
        try:
            parsed = ast.literal_eval(raw)
            if isinstance(parsed, list):
                return [str(s).strip().strip("'\"[]{}()").strip() for s in parsed if s]
            elif isinstance(parsed, str):
                return [parsed.strip().strip("'\"[]{}()").strip()]
        except (ValueError, SyntaxError):
            pass

    # Fallback: split by common delimiters
    skills = [s.strip().strip("'\"[]{}()").strip() for s in raw.replace(";", ",").replace("|", ",").split(",")]
    return [s for s in skills if s and len(s) > 2]


class VietJobsAggregator:
    """
    Aggregates VietJobs search results into market statistics.
    """

    def __init__(self, jobs: list[dict]):
        """
        Initialize aggregator with job postings.

        Args:
            jobs: List of job dicts from SemanticRetriever.search_vietjobs()
        """
        self.jobs = jobs

    def aggregate(self) -> dict:
        """
        Compute aggregated market statistics.

        Returns:
            Dict with market context:
            - job_count: Total number of matching jobs
            - salary: Dict with min, max, avg (in VND)
            - top_locations: List of (location, count) tuples
            - top_technical_skills: List of (skill, count) tuples
            - top_soft_skills: List of (skill, count) tuples
            - experience_levels: Dict with experience level counts
        """
        if not self.jobs:
            return self._empty_result()

        result = {
            "job_count": len(self.jobs),
            "salary": self._compute_salary_stats(),
            "top_locations": self._get_top_locations(top_n=5),
            "top_technical_skills": self._get_top_technical_skills(top_n=10),
            "top_soft_skills": self._get_top_soft_skills(top_n=10),
            "experience_levels": self._get_experience_distribution(),
        }

        logger.info(f"Aggregated {len(self.jobs)} jobs: "
                    f"salary_avg={result['salary'].get('avg', 'N/A')}, "
                    f"top_location={result['top_locations'][0][0] if result['top_locations'] else 'N/A'}")
        return result

    def _compute_salary_stats(self) -> dict:
        """Compute salary statistics from job postings.

        VietJobs dataset stores salary in MILLIONS VND.
        E.g., salary_avg=34 means 34,000,000 VND.
        """
        salaries = []
        for job in self.jobs:
            salary_min = job.get("salary_min", 0)
            salary_max = job.get("salary_max", 0)

            # Try to parse salary_avg if provided as string
            salary_avg_str = job.get("salary_avg", "")
            if salary_avg_str:
                try:
                    # Extract numeric value
                    match = re.search(r"([\d.]+)", str(salary_avg_str))
                    if match:
                        val = float(match.group(1))
                        # VietJobs stores in millions, convert to VND
                        if val < 1000:  # Likely in millions
                            salaries.append(val * 1_000_000)
                        else:
                            salaries.append(val)
                        continue
                except (ValueError, TypeError):
                    pass

            # Use min/max average
            if salary_min > 0 and salary_max > 0:
                # Convert from millions to VND
                if salary_min < 1000:
                    salary_min *= 1_000_000
                if salary_max < 1000:
                    salary_max *= 1_000_000
                salaries.append((salary_min + salary_max) / 2)
            elif salary_max > 0:
                if salary_max < 1000:
                    salary_max *= 1_000_000
                salaries.append(salary_max)
            elif salary_min > 0:
                if salary_min < 1000:
                    salary_min *= 1_000_000
                salaries.append(salary_min)

        if not salaries:
            return {"min": 0, "max": 0, "avg": 0, "currency": "VND"}

        return {
            "min": int(min(salaries)),
            "max": int(max(salaries)),
            "avg": int(sum(salaries) / len(salaries)),
            "currency": "VND",
            "sample_size": len(salaries),
        }

    def _get_top_locations(self, top_n: int = 5) -> list[tuple[str, int]]:
        """Get most common job locations, deduplicated and normalized."""
        locations = []
        for job in self.jobs:
            location = job.get("location", "").strip()
            if location:
                # Normalize: lowercase for dedup, then title case for display
                normalized = location.lower().strip()
                # Map common variants
                normalized = normalized.replace("tp hcm", "hồ chí minh").replace("hcm", "hồ chí minh")
                normalized = normalized.replace("hn", "hà nội").replace("ha noi", "hà nội")
                locations.append(normalized.title())

        counter = Counter(locations)
        return counter.most_common(top_n)

    def _get_top_technical_skills(self, top_n: int = 10) -> list[tuple[str, int]]:
        """Get most in-demand technical skills."""
        skill_counter = Counter()

        for job in self.jobs:
            skills_raw = job.get("technical_skills", "")
            skills = _clean_skill_string(skills_raw)
            # Clean each skill: remove quotes, brackets, extra whitespace
            skills = [re.sub(r"['\"\[\]]", "", s).strip() for s in skills]
            skills = [s for s in skills if s and len(s) > 2]
            skill_counter.update(skills)

        return skill_counter.most_common(top_n)

    def _get_top_soft_skills(self, top_n: int = 10) -> list[tuple[str, int]]:
        """Get most in-demand soft skills."""
        skill_counter = Counter()

        for job in self.jobs:
            skills_raw = job.get("soft_skills", "")
            skills = _clean_skill_string(skills_raw)
            skills = [re.sub(r"['\"\[\]]", "", s).strip() for s in skills]
            skills = [s for s in skills if s and len(s) > 2]
            skill_counter.update(skills)

        return skill_counter.most_common(top_n)

    def _get_experience_distribution(self) -> dict:
        """Get distribution of experience requirements."""
        experience_counter = Counter()

        for job in self.jobs:
            exp = job.get("experience_required", "").strip()
            if exp:
                experience_counter[exp] += 1

        return dict(experience_counter.most_common())

    @staticmethod
    def _empty_result() -> dict:
        """Return empty aggregation result."""
        return {
            "job_count": 0,
            "salary": {"min": 0, "max": 0, "avg": 0, "currency": "VND"},
            "top_locations": [],
            "top_technical_skills": [],
            "top_soft_skills": [],
            "experience_levels": {},
        }
