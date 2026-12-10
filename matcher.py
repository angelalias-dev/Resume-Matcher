"""Core logic: compare a resume with a job description."""
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Add more skills here to suit the jobs you apply for.
SKILLS = [
    "python", "java", "c++", "sql", "javascript", "html", "css",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch",
    "machine learning", "deep learning", "nlp", "computer vision",
    "statistics", "data visualization", "power bi", "tableau", "excel",
    "flask", "fastapi", "streamlit", "git", "docker", "aws",
    "data structures", "algorithms", "communication",
]


def find_skills(text):
    """Return the set of known skills that appear in the text."""
    text = " ".join(text.lower().split())  # lower case, single spaces
    found = set()
    for skill in SKILLS:
        # Match whole words only, so "java" does not match "javascript".
        pattern = r"(?<![\w+#])" + re.escape(skill) + r"(?![\w+#])"
        if re.search(pattern, text):
            found.add(skill)
    return found


def text_similarity(resume, job):
    """Similarity of wording, from 0 to 1 (TF-IDF + cosine similarity)."""
    try:
        vectors = TfidfVectorizer(stop_words="english").fit_transform([resume, job])
    except ValueError:  # no usable words
        return 0.0
    return float(cosine_similarity(vectors[0], vectors[1])[0][0])


def analyze(resume, job):
    wanted = find_skills(job)
    have = find_skills(resume)
    similarity = text_similarity(resume, job)

    if wanted:
        coverage = len(wanted & have) / len(wanted)
        score = 0.7 * coverage + 0.3 * similarity  # skills matter more
    else:
        score = similarity

    return {
        "score": round(score * 100),
        "matched": sorted(wanted & have),
        "missing": sorted(wanted - have),
    }


# Headings that start a section where skills are actually put to use.
PROOF_HEADINGS = ("project", "experience", "internship")
OTHER_HEADINGS = ("education", "skill", "strength", "certification", "achievement",
                  "summary", "objective", "hobbies", "interest", "language",
                  "activities", "declaration", "contact")
SOFT_SKILLS = {"communication"}  # hard to prove with a project line


def check_evidence(resume):
    """Split resume skills into (shown in projects/experience, not shown).

    Returns None if no Projects or Experience heading is found.
    Needs the resume text with its line breaks kept.
    """
    proof_lines, in_proof, found_heading = [], False, False
    for line in resume.splitlines():
        words = line.lower().strip(" :-|").split()
        if 0 < len(words) <= 3:  # headings are short lines
            if any(w.startswith(PROOF_HEADINGS) for w in words):
                in_proof = found_heading = True
                continue
            if any(w.startswith(OTHER_HEADINGS) for w in words):
                in_proof = False
                continue
        if in_proof:
            proof_lines.append(line)

    if not found_heading:
        return None
    skills = find_skills(resume) - SOFT_SKILLS
    shown = skills & find_skills("\n".join(proof_lines))
    return sorted(shown), sorted(skills - shown)
