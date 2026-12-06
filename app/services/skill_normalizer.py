import re

SKILL_VARIANTS = {
    "REST APIs": ["REST API", "RESTful API"],
    "PostgreSQL": ["Postgres", "Postgre SQL"],
    "scikit-learn": ["scikit learn", "sklearn"],
    "Node.js": ["NodeJS"],
}


def _clean_skill(skill: str) -> str:
    return re.sub(r"\s+", " ", skill.strip()).casefold()


_SKILL_LOOKUP = {
    _clean_skill(spelling): _clean_skill(standardized_name)
    for standardized_name, variants in SKILL_VARIANTS.items()
    for spelling in [standardized_name, *variants]
}


def normalize_skill(skill: str) -> str:
    cleaned = _clean_skill(skill)
    return _SKILL_LOOKUP.get(cleaned, cleaned)
