"""Rule-based resume scoring (out of 100) and job description matching."""
import re

from .data import load_courses, load_roles
from .ml import predict_roles, similarity
from .nlp import find_skills, keywords, stemmer, stems

SECTIONS = {
    "Summary / Objective": r"summary|objective|profile|about me",
    "Education": r"education|academic|qualification",
    "Skills": r"skills|technologies|tech stack",
    "Projects": r"projects?",
    "Experience / Internship": r"experience|internships?|employment",
    "Certifications": r"certifications?|certificates?|courses",
}

ACTION_VERBS = ["built", "developed", "designed", "implemented", "created", "led",
                "improved", "automated", "analyzed", "deployed", "optimized", "managed"]


def find_sections(text):
    """A section counts only if a short line (a heading) mentions it."""
    headings = [line.strip() for line in text.splitlines() if 0 < len(line.strip()) <= 40]
    return {name: any(re.search(rf"\b(?:{pattern})\b", h, re.IGNORECASE) for h in headings)
            for name, pattern in SECTIONS.items()}


def contact_checks(text):
    return {
        "Email": bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)),
        "Phone": bool(re.search(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)", text)),
        "LinkedIn": "linkedin.com/" in text.lower(),
        "GitHub": "github.com/" in text.lower(),
    }


def match_job_description(text, job_description):
    wanted = keywords(job_description)
    resume_stems = stems(text)
    missing = [w for w in wanted if stemmer.stem(w) not in resume_stems]
    coverage = (len(wanted) - len(missing)) / len(wanted) if wanted else 0
    return {"coverage": round(coverage * 100), "similarity": similarity(text, job_description),
            "missing": missing[:15]}


def analyze(text, role, job_description=""):
    skills = load_roles()[role]
    found = find_skills(text, skills)
    missing = [s for s in skills if s not in found]
    sections = find_sections(text)
    contacts = contact_checks(text)
    resume_stems = stems(text)
    verbs = [v for v in ACTION_VERBS if stemmer.stem(v) in resume_stems]
    word_count = len(text.split())
    numbers = len(re.findall(r"\b\d+(?:\.\d+)?\s?(?:%|\+|users|students|records)", text, re.IGNORECASE))

    breakdown = {  # name: [points earned, maximum]
        "Role skills": [round(40 * len(found) / len(skills)), 40],
        "Resume sections": [round(25 * sum(sections.values()) / len(sections)), 25],
        "Contact details": [round(15 * sum(contacts.values()) / len(contacts)), 15],
        "Action verbs": [min(len(verbs), 5) * 2, 10],
        "Length and impact": [(5 if 200 <= word_count <= 800 else 2) + (5 if numbers >= 2 else 0), 10],
    }

    tips = [f"Add a '{name}' section." for name, ok in sections.items() if not ok]
    tips += [f"Add your {name} link or detail at the top." for name, ok in contacts.items() if not ok]
    if len(verbs) < 5:
        tips.append("Start project bullet points with action verbs such as Built, Designed or Automated.")
    if numbers < 2:
        tips.append("Add measurable results, for example 'reduced manual work by 40%'. Use only true figures.")
    if word_count < 200:
        tips.append("The resume is short. Describe your projects in more detail.")
    elif word_count > 800:
        tips.append("The resume is long. A fresher resume should fit on one page.")

    courses = load_courses()
    return {
        "score": sum(points for points, _ in breakdown.values()),
        "breakdown": breakdown,
        "found": found,
        "missing": missing,
        "sections": sections,
        "contacts": contacts,
        "word_count": word_count,
        "tips": tips,
        "predicted": predict_roles(find_skills(
            text, sorted({s for group in load_roles().values() for s in group}))).to_dict("records"),
        "courses": [{"skill": s, **courses[s]} for s in missing if s in courses],
        "match": match_job_description(text, job_description) if job_description else None,
    }
