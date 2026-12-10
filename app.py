"""Polished Streamlit interface for JobMatch.
Run with: python -m streamlit run app.py
"""
import html
from io import BytesIO

import streamlit as st
from pypdf import PdfReader

from matcher import analyze, check_evidence


st.set_page_config(
    page_title="JobMatch | Find your fit",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------- Visual styling ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');

    :root {
        --navy: #172B4D;
        --blue: #315EAA;
        --blue-dark: #244B91;
        --muted: #66758C;
        --line: #E5EAF2;
        --surface: #FFFFFF;
        --page: #F5F7FB;
        --green: #16845B;
        --red: #C34F55;
        --amber: #A66A16;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background: var(--page);
        color: var(--navy);
    }
    .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    header[data-testid="stHeader"] {
        background: transparent;
    }
    #MainMenu, footer {visibility: hidden;}

    .brand-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 1.5rem;
    }
    .brand-mark {
        width: 44px;
        height: 44px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 23px;
        background: linear-gradient(135deg, #416FC1, #244B91);
        box-shadow: 0 7px 18px rgba(49, 94, 170, .20);
    }
    .brand-name {
        font: 800 1.35rem 'Manrope', sans-serif;
        letter-spacing: -.6px;
        color: var(--navy);
    }
    .brand-caption {
        color: var(--muted);
        font-size: .76rem;
        margin-top: -2px;
    }
    .hero {
        padding: 2rem 2.1rem;
        border-radius: 22px;
        color: white;
        background: linear-gradient(115deg, #1C345B 0%, #315EAA 70%, #4779C5 100%);
        box-shadow: 0 12px 30px rgba(31, 65, 117, .12);
        margin-bottom: 1.5rem;
    }
    .hero-kicker {
        color: #D9E6FA;
        font-size: .78rem;
        font-weight: 700;
        letter-spacing: 1.4px;
        text-transform: uppercase;
        margin-bottom: .65rem;
    }
    .hero h1 {
        font: 800 clamp(1.8rem, 4vw, 2.65rem) 'Manrope', sans-serif;
        letter-spacing: -1.2px;
        line-height: 1.15;
        color: white;
        margin: 0 0 .7rem 0;
    }
    .hero p {
        color: #E5EDFA;
        font-size: 1rem;
        line-height: 1.65;
        max-width: 650px;
        margin: 0;
    }
    .hero-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 9px;
        margin-top: 1.2rem;
    }
    .hero-pill {
        border: 1px solid rgba(255,255,255,.24);
        background: rgba(255,255,255,.10);
        border-radius: 30px;
        padding: 6px 11px;
        font-size: .75rem;
        color: #F3F7FF;
    }
    .section-heading {
        font: 700 1.12rem 'Manrope', sans-serif;
        color: var(--navy);
        margin: .3rem 0 .25rem 0;
    }
    .section-sub {
        color: var(--muted);
        font-size: .88rem;
        margin-bottom: 1rem;
    }
    .input-card {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 17px;
        padding: 1.15rem 1.2rem .9rem 1.2rem;
        min-height: 100%;
        box-shadow: 0 5px 18px rgba(25, 47, 79, .035);
    }
    .input-card-title {
        font: 700 1rem 'Manrope', sans-serif;
        color: var(--navy);
        margin-bottom: .25rem;
    }
    .input-card-sub {
        color: var(--muted);
        font-size: .8rem;
        margin-bottom: .9rem;
    }
    div[data-testid="stFileUploader"] section {
        background: #F8FAFD;
        border: 1px dashed #B8C9E3;
        border-radius: 12px;
    }
    div[data-testid="stTextArea"] textarea {
        background: #F8FAFD;
        border: 1px solid #DCE4F0;
        border-radius: 12px;
        color: var(--navy);
        font-family: 'DM Sans', sans-serif;
    }
    div[data-testid="stTextArea"] textarea:focus {
        border-color: #6C91CB;
        box-shadow: 0 0 0 2px rgba(49,94,170,.10);
    }
    .stButton > button {
        border-radius: 12px;
        min-height: 3.05rem;
        font-weight: 700;
        border: 0;
        background: linear-gradient(100deg, #315EAA, #244B91);
        box-shadow: 0 7px 16px rgba(49,94,170,.18);
    }
    .stButton > button:hover {
        background: linear-gradient(100deg, #244B91, #1C3D78);
        border: 0;
        color: white;
    }
    .result-panel {
        background: white;
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 1.2rem 1.3rem;
        box-shadow: 0 5px 18px rgba(25,47,79,.035);
        height: 100%;
    }
    .result-label {
        color: var(--muted);
        text-transform: uppercase;
        letter-spacing: .9px;
        font-size: .7rem;
        font-weight: 700;
    }
    .score-number {
        font: 800 3rem 'Manrope', sans-serif;
        color: var(--navy);
        letter-spacing: -2px;
        line-height: 1.15;
        margin: .35rem 0 .55rem 0;
    }
    .score-note {
        color: var(--muted);
        font-size: .82rem;
        margin-top: .5rem;
    }
    .mini-stat {
        background: white;
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 1.05rem 1.1rem;
        box-shadow: 0 5px 18px rgba(25,47,79,.025);
        height: 100%;
    }
    .mini-stat-label {
        color: var(--muted);
        font-size: .78rem;
        margin-bottom: .35rem;
    }
    .mini-stat-value {
        font: 800 1.65rem 'Manrope', sans-serif;
        color: var(--navy);
    }
    .mini-stat-foot {
        color: var(--muted);
        font-size: .72rem;
        margin-top: .15rem;
    }
    .skill-chip {
        display: inline-block;
        padding: 6px 11px;
        border-radius: 30px;
        margin: 4px 5px 4px 0;
        font-size: .78rem;
        font-weight: 600;
    }
    .chip-green { color: #176B4D; background: #E8F5EE; border: 1px solid #D1EBDD; }
    .chip-red { color: #A83E49; background: #FCEDEF; border: 1px solid #F4D9DD; }
    .chip-amber { color: #8B5A13; background: #FFF4DF; border: 1px solid #F3E4C5; }
    .sub-card {
        margin-bottom: 14px;
        background: white;
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 1.1rem 1.2rem;
        height: 100%;
    }
    .sub-card-title {
        font: 700 1rem 'Manrope', sans-serif;
        color: var(--navy);
        margin-bottom: .7rem;
    }
    .muted-small {
        color: var(--muted);
        font-size: .8rem;
        line-height: 1.55;
    }
    .footer-note {
        color: #8793A5;
        font-size: .75rem;
        text-align: center;
        padding-top: 2rem;
    }
    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 14px 16px;
    }
    div[data-testid="stProgress"] > div > div {
        background-color: #315EAA;
    }
    .stDownloadButton button {
        background: white;
        color: var(--navy);
        border: 1px solid var(--line);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


NAMES = {"sql": "SQL", "nlp": "NLP", "aws": "AWS", "html": "HTML", "css": "CSS",
         "numpy": "NumPy", "power bi": "Power BI", "javascript": "JavaScript",
         "tensorflow": "TensorFlow", "pytorch": "PyTorch", "fastapi": "FastAPI",
         "scikit-learn": "scikit-learn"}


def skill_card(title, skills, tone):
    """Render a titled card with its skills inside, safely escaped."""
    chips = "".join(
        f'<span class="skill-chip chip-{tone}">{html.escape(NAMES.get(s, s.title()))}</span>'
        for s in skills
    ) or '<span class="muted-small">No skills found in this category.</span>'
    st.markdown(f'<div class="sub-card"><div class="sub-card-title">{title}</div>{chips}</div>',
                unsafe_allow_html=True)


def read_resume(pdf_file):
    """Extract selectable text from each page of an uploaded PDF."""
    reader = PdfReader(pdf_file)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def render_results(resume_text, job_text):
    """Run the existing matcher and display its results."""
    with st.spinner("Reading your resume and comparing it with the job description..."):
        result = analyze(resume_text, job_text)
        evidence = check_evidence(resume_text)

    score = result["score"]
    matched = result["matched"]
    missing = result["missing"]
    wanted = len(matched) + len(missing)

    st.markdown("---")
    st.markdown('<div class="section-heading">Your job match report</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Here is how your resume compares with the skills '
        'and language in the job description.</div>',
        unsafe_allow_html=True,
    )

    score_col, stats_col = st.columns([1.15, 2], gap="large")
    with score_col:
        st.markdown(
            f"""
            <div class="result-panel">
                <div class="result-label">Overall match score</div>
                <div class="score-number">{score}%</div>
                <div class="muted-small">Combined score based on skill coverage
                and text similarity.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(score / 100 if score else 0)
    with stats_col:
        one, two = st.columns(2, gap="medium")
        with one:
            st.markdown(
                f"""
                <div class="mini-stat">
                    <div class="mini-stat-label">Skills matched</div>
                    <div class="mini-stat-value">{len(matched)} <span style="font-size:.9rem;color:#7C899B">/ {wanted}</span></div>
                    <div class="mini-stat-foot">Found in your resume</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with two:
            st.markdown(
                f"""
                <div class="mini-stat">
                    <div class="mini-stat-label">Skills to develop</div>
                    <div class="mini-stat-value">{len(missing)}</div>
                    <div class="mini-stat-foot">Present in the job description</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    matched_col, missing_col = st.columns(2, gap="medium")
    with matched_col:
        skill_card("✓ Skills found in your resume", matched, "green")
    with missing_col:
        skill_card("＋ Skills not found", missing, "red")

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Evidence check</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">This checks whether technical skills are mentioned '
        'under a Projects, Experience or Internship section.</div>',
        unsafe_allow_html=True,
    )

    if evidence is None:
        st.info("No Projects, Experience or Internship heading was found, so the evidence check was skipped.")
    else:
        shown, unproven = evidence
        proof_col, claim_col = st.columns(2, gap="medium")
        with proof_col:
            skill_card("✓ Skills supported by your work", shown, "green")
        with claim_col:
            skill_card("! Listed, but not found in work sections", unproven, "amber")
        if unproven:
            st.warning(
                "An interviewer may ask you how you used these skills. "
                "If you have relevant experience, consider adding a genuine example to your resume."
            )

    # Plain-text report download; analysis logic remains in matcher.py.
    report_lines = [
        "JOBMATCH - RESUME ANALYSIS REPORT",
        "=" * 36,
        f"Match score: {score}%",
        f"Skills matched: {len(matched)} / {wanted}",
        f"Skills not found: {len(missing)}",
        "",
        "MATCHED SKILLS",
        ", ".join(matched) if matched else "None",
        "",
        "SKILLS NOT FOUND",
        ", ".join(missing) if missing else "None",
    ]
    if evidence is not None:
        shown, unproven = evidence
        report_lines.extend([
            "",
            "EVIDENCE CHECK",
            "Supported by work sections: " + (", ".join(shown) if shown else "None"),
            "Not found in work sections: " + (", ".join(unproven) if unproven else "None"),
        ])
    st.download_button(
        "⬇  Download analysis report",
        data="\n".join(report_lines).encode("utf-8"),
        file_name="jobmatch_report.txt",
        mime="text/plain",
        use_container_width=True,
    )


# ---------- Page header ----------
st.markdown(
    """
    <div class="brand-row">
        <div class="brand-mark">◎</div>
        <div>
            <div class="brand-name">JobMatch</div>
            <div class="brand-caption">A clearer path to your next opportunity</div>
        </div>
    </div>
    <div class="hero">
        <div class="hero-kicker">Your career, one step closer</div>
        <h1>Know your fit before you apply.</h1>
        <p>Compare your resume with a job description, discover the skills you already have,
        and find the gaps you can work on next.</p>
        <div class="hero-pills">
            <span class="hero-pill">✦ Resume analysis</span>
            <span class="hero-pill">✓ Skill matching</span>
            <span class="hero-pill">⌁ Evidence check</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-heading">Start your job match</div>',
            unsafe_allow_html=True)
st.markdown(
    '<div class="section-sub">Add your resume and the job description you want to compare it with.</div>',
    unsafe_allow_html=True,
)

resume_col, job_col = st.columns(2, gap="large")

with resume_col:
    with st.container(border=True):
        st.markdown("**📄 Your resume**")
        st.caption("Upload your latest resume as a PDF file.")
        pdf = st.file_uploader(
            "Choose a PDF resume",
            type=["pdf"],
            label_visibility="collapsed",
            help="Use a text-based PDF. Scanned image-only PDFs are not supported.",
        )
        if pdf:
            st.success(f"Ready to analyze: {pdf.name}")

with job_col:
    with st.container(border=True):
        st.markdown("**💼 Job description**")
        st.caption("Paste the role details, responsibilities and required skills.")
        job = st.text_area(
            "Paste job description",
            height=190,
            placeholder="Example: We are looking for a Python developer with SQL, data analysis, machine learning...",
            label_visibility="collapsed",
        )

st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
analyze_clicked = st.button("✦  Analyze my resume", type="primary", use_container_width=True)

if analyze_clicked:
    if not pdf or not job.strip():
        st.warning("Please upload your resume and paste a job description before analyzing.")
    else:
        try:
            resume = read_resume(pdf)
            if not resume.strip():
                st.error("No selectable text was found in this PDF. Scanned or image-only PDFs are not supported.")
            else:
                render_results(resume, job)
        except Exception as exc:
            st.error(f"We couldn't read this PDF. Please try another PDF file. Details: {exc}")

st.markdown(
    """
    <div class="footer-note">
        JobMatch · Resume insights to help you prepare for your next opportunity
    </div>
    """,
    unsafe_allow_html=True,
)
