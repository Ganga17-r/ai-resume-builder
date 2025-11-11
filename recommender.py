# recommender.py
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def clean_text(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def score_resume_against_job(resume_text, job_text):
    """Return float score between 0 and 1 (similarity)."""
    r = clean_text(resume_text)
    j = clean_text(job_text)
    docs = [r, j]
    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        tfidf = vectorizer.fit_transform(docs)
        score = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
    except Exception:
        score = 0.0
    return float(score)

def extract_missing_keywords(resume_text, job_text, top_n=12):
    """Return list of missing words (ordered by appearance in job_text)."""
    r = clean_text(resume_text)
    j = clean_text(job_text)
    resume_words = set([w for w in r.split() if len(w) > 2])
    job_words = [w for w in j.split() if len(w) > 2]
    missing = []
    for w in job_words:
        if w not in resume_words and w not in missing:
            missing.append(w)
        if len(missing) >= top_n:
            break
    return missing

def suggest_bullets(parsed_resume, job_text, top_n=6):
    """Create simple rule-based suggested bullets from missing keywords or parsed info.
       parsed_resume is expected to be a dict with a 'skills' list (may be empty).
    """
    missing = extract_missing_keywords(" ".join(parsed_resume.get("skills", [])), job_text, top_n=top_n)
    bullets = []
    for kw in missing:
        if kw in ("python", "flask", "django", "javascript", "react", "node"):
            bullets.append(f"Built projects using {kw} delivering real improvements in reliability and performance.")
        elif kw in ("sql", "postgres", "mysql", "mongodb"):
            bullets.append(f"Designed and optimized database schemas and queries using {kw}.")
        elif kw in ("aws", "azure", "gcp", "docker", "kubernetes"):
            bullets.append(f"Deployed applications and managed infrastructure using {kw}.")
        else:
            bullets.append(f"Hands-on experience with {kw} in practical projects.")
    return bullets

def insert_keywords_into_resume(resume_text, missing_keywords, section_preference="skills"):
    """
    Safely insert missing keywords into a Skills or Summary section.
    If neither section is found, append a 'Skills:' block at the end.
    """
    if not missing_keywords:
        return resume_text or ""

    insertion = ", ".join(missing_keywords[:12])
    text = (resume_text or "").rstrip()

    # find Skills block
    skills_regex = re.compile(r"(skills[:\-\s])([\s\S]?)(\n{2,}|$)", re.IGNORECASE)
    m = skills_regex.search(text)
    if m and section_preference == "skills":
        before = text[:m.start(2)]
        body = m.group(2).strip()
        after = text[m.end(2):]
        if body:
            existing = [w.strip() for w in re.split(r"[,\n]+", body) if w.strip()]
            new_items = [k for k in missing_keywords if k not in existing]
            if new_items:
                new_body = body.rstrip().rstrip(".") + ", " + ", ".join(new_items)
            else:
                new_body = body
        else:
            new_body = insertion
        return before + new_body + after

    # try summary
    summary_regex = re.compile(r"(summary[:\-\s])([\s\S]?)(\n{2,}|$)", re.IGNORECASE)
    m2 = summary_regex.search(text)
    if m2 and section_preference == "summary":
        before = text[:m2.start(2)]
        body = m2.group(2).strip()
        after = text[m2.end(2):]
        if body:
            new_body = body + " | Skills: " + insertion
        else:
            new_body = "Skills: " + insertion
        return before + new_body + after

    # fallback: append skills at end
    return text + "\n\nSkills: " + insertion + "\n"
    # append to recommender.py
import re

def insert_keywords_into_resume(resume_text, missing_keywords, section_preference='skills'):
    """
    Safely insert missing keywords into a Skills or Summary section.
    Returns modified resume text (string).
    """
    if not missing_keywords:
        return resume_text or ""

    insertion = ', '.join(missing_keywords[:12])
    text = (resume_text or "").rstrip()

    # find Skills block
    skills_regex = re.compile(r"(skills[:\-\s])([\s\S]?)(\n{2,}|$)", re.IGNORECASE)
    m = skills_regex.search(text)
    if m and section_preference == 'skills':
        before = text[:m.start(2)]
        body = m.group(2).strip()
        after = text[m.end(2):]
        if body:
            existing = [w.strip() for w in re.split(r"[,\n]+", body) if w.strip()]
            new_items = [k for k in missing_keywords if k not in existing]
            if new_items:
                new_body = body.rstrip().rstrip(".") + ", " + ", ".join(new_items)
            else:
                new_body = body
        else:
            new_body = insertion
        return before + new_body + after

    # try summary
    summary_regex = re.compile(r"(summary[:\-\s])([\s\S]?)(\n{2,}|$)", re.IGNORECASE)
    m2 = summary_regex.search(text)
    if m2 and section_preference == 'summary':
        before = text[:m2.start(2)]
        body = m2.group(2).strip()
        after = text[m2.end(2):]
        if body:
            new_body = body + " | Skills: " + insertion
        else:
            new_body = "Skills: " + insertion
        return before + new_body + after

    # fallback append
    return text + "\n\nSkills: " + insertion + "\n"