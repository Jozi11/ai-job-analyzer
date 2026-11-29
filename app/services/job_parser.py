import re

from app.models.parsed_job import ParsedJob

SKILL_ALIASES = {
    "Python": ["Python"],
    "SQL": ["SQL"],
    "Git": ["Git"],
    "Docker": ["Docker"],
    "Statistics": ["Statistics", "Statistik"],
}


def extract_skills(text: str) -> list[str]:
    skills = []
    for skill, aliases in SKILL_ALIASES.items():
        if any(re.search(rf'\b{re.escape(alias)}\b', text, re.IGNORECASE) for alias in aliases):
            skills.append(skill)
    return skills


def extract_experience_years(text: str) -> int | None:
    match = re.search(r'(\d+)\s*\+?\s*-?\s*(?:years?|jahre?n?)\b', text, re.IGNORECASE)
    return int(match.group(1)) if match else None


def parse_job_text(text: str) -> ParsedJob:
    lines = text.strip().splitlines()
    # Assumes the title is the first line; single-line input is not handled.
    title = lines[0].strip() if lines else ""
    skills = extract_skills(text)
    experience_years = extract_experience_years(text)
    return ParsedJob(title=title, required_skills=skills, experience_years=experience_years)