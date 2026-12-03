import re

from app.models.parsed_job import ParsedJob

SKILL_ALIASES = {
    "Python": ["Python"],
    "SQL": ["SQL"],
    "Git": ["Git"],
    "Docker": ["Docker"],
    "Statistics": ["Statistics", "Statistik"],
    "JavaScript": ["JavaScript", "Javascript", "Java Script"],
    "TypeScript": ["TypeScript", "Typescript"],
    "Java": ["Java"],
    "Kubernetes": ["Kubernetes", "K8s", "K8S"],
    "Terraform": ["Terraform"],
    "AWS": ["AWS", "Amazon Web Services"],
    "Azure": ["Azure", "Microsoft Azure"],
    "PostgreSQL": ["PostgreSQL", "Postgres", "Postgre SQL"],
    "MongoDB": ["MongoDB", "Mongo"],
    "React": ["React", "React.js", "ReactJS"],
    "Node.js": ["Node.js", "NodeJS"],
    "Machine Learning": ["Machine Learning", "ML", "Maschinelles Lernen"],
    "Data Science": ["Data Science", "Datenwissenschaft"],
    "CI/CD": ["CI/CD", "CICD", "Continuous Integration", "Continuous Delivery", "Continuous Deployment"],
    "Agile": ["Agile", "Agil", "Scrum", "Kanban"]
}

GENDER_SUFFIX_RE = re.compile(
    r"\s*\(?\s*\b[mwfdx]\s*/\s*[mwfdx]\s*(?:/\s*(?:[mwfdx]|divers\w*)\s*)?\)?\s*$",
    re.IGNORECASE,
)


def extract_skills(text: str) -> list[str]:
    skills = []
    for skill, aliases in SKILL_ALIASES.items():
        if any(re.search(rf'\b{re.escape(alias)}\b', text, re.IGNORECASE) for alias in aliases):
            skills.append(skill)
    return skills


def extract_experience_years(text: str) -> int | None:
    match = re.search(
        r"(\d+)(?:\s*-\s*\d+)?\s*\+?\s*-?\s*(?:years?|jahre?n?)\b",
        text,
        re.IGNORECASE,
    )
    return int(match.group(1)) if match else None


def parse_job_text(text: str) -> ParsedJob:
    lines = text.strip().splitlines()
    # Assumes the title is the first line; single-line input is not handled.
    title = lines[0].strip() if lines else ""
    title = GENDER_SUFFIX_RE.sub("", title).strip()
    skills = extract_skills(text)
    experience_years = extract_experience_years(text)
    return ParsedJob(title=title, required_skills=skills, experience_years=experience_years)
