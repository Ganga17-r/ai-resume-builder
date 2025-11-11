# resume_parser.py
import re

def parse_text_resume(text):
    """
    Very light-weight parser: extract a 'skills' list if there's a 'Skills:' line.
    Returns dict with at least {'skills': [...]}.
    """
    if not text:
        return {"skills": []}
    # find "Skills:" line if present
    m = re.search(r"skills[:\-\s]*(.+)", text, re.IGNORECASE)
    if m:
        skills_line = m.group(1).strip()
        # split on commas or vertical bars or newlines
        parts = re.split(r"[,\|;\n]+", skills_line)
        skills = [p.strip().lower() for p in parts if p.strip()]
    else:
        skills = []
    return {"skills": skills}