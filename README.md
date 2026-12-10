# 🎯 JobMatch: Resume and Job Description Analyzer

JobMatch compares a resume with a job description. It shows which skills match, which are missing, and which listed skills are not mentioned in any project or experience.

![JobMatch results for a fictional sample resume](jobmatch-demo.png)

## 🚀 Live Demo

Try the application here:

[JobMatch – Live Application](https://jobmatch-resume-analyzer.streamlit.app/)

## Features

- **Match score** based on skill coverage and wording similarity
- **Matched and missing skills** shown side by side
- **Evidence check** for skills not mentioned under Projects, Experience or Internship
- **Downloadable report** as a text file

## Tech stack

Python, Streamlit, scikit-learn (TF-IDF and cosine similarity), pypdf

## Run it locally

Download or clone this repository, open a terminal in its folder, then run:

```
pip install -r requirements.txt
python -m streamlit run app.py
```

## How it works

1. `pypdf` extracts the text from the resume.
2. Both texts are searched for skills from a predefined list, matching whole words.
3. TF-IDF and cosine similarity measure how alike the wording is.
4. Match score = 70% skill coverage + 30% wording similarity. If the job description has no listed skills, only similarity is used.
5. The evidence check looks for each resume skill inside the work sections. Communication is left out.

## Project structure

| File | Purpose |
|---|---|
| `app.py` | User interface |
| `matcher.py` | Skill matching, scoring and evidence check |
| `requirements.txt` | Python packages |

## Limitations

- Only skills in the list inside `matcher.py` are detected.
- Synonyms are not understood, for example "ML" and "machine learning".
- Scanned (image-only) PDFs are not supported.
- The evidence check depends on clear section headings.
- The 70/30 weighting was chosen by hand and has not been validated.
- This is not a copy of any employer's screening system, so a high score does not guarantee shortlisting.

## Future improvements

- Synonym handling
- Skill gap learning roadmap
- Sentence embeddings, compared against TF-IDF
- Evaluation against human-scored resume and job pairs
