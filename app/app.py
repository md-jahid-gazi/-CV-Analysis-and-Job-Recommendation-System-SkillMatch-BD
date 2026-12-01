from pathlib import Path
import sys
import re
import base64
import hashlib

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Install/check Python dependencies before importing project libraries.
from scripts.bootstrap_dependencies import ensure_python_dependencies
ensure_python_dependencies()


import pandas as pd
import streamlit as st
from src.cv_parser import read_cv, extract_cv_profile
from src.matching.matcher import rank_jobs, aggregate_top_job_gaps
from src.salary.salary_estimator import (
    salary_statistics, comparable_salary_records, salary_is_eligible,
    load_salary_model, predict_salary,
)

st.set_page_config(page_title="SkillMatch BD", page_icon="🎯", layout="centered")
CERT_LABELS = {
    "ccna": "CCNA", "comptia security+": "CompTIA Security+", "security+": "CompTIA Security+",
    "az-104": "Microsoft AZ-104", "az-900": "Microsoft AZ-900", "rhcsa": "RHCSA",
    "aws solutions architect": "AWS Solutions Architect", "pmp": "PMP", "cissp": "CISSP",
    "cisa": "CISA", "mtcna": "MTCNA", "mtcre": "MTCRE", "itil": "ITIL", "ceh": "CEH",
}



def recover_job_title(row):
    """Return a real job designation, or an empty string when it is unavailable."""
    aliases = ("job_title", "title", "designation", "position", "job_position",
               "post_name", "post", "job_name", "vacancy_title")
    for key in aliases:
        value = str(row.get(key, "") or "").strip()
        if value and value.casefold() not in {
            "nan", "none", "null", "unknown", "not specified",
            "job title needs review", "unspecified designation"
        }:
            return value

    circular = str(row.get("full_text", row.get("text", row.get("description", ""))) or "")
    lines = [re.sub(r"\s+", " ", x).strip(" -|•\t") for x in circular.splitlines()[:60]]
    for i, line in enumerate(lines):
        match = re.match(
            r"(?i)^(?:job title|designation|position|job position|post|vacancy)\s*[:：-]\s*(.+)$",
            line
        )
        if match and 3 <= len(match.group(1).strip()) <= 100:
            return match.group(1).strip()
        if re.match(r"(?i)^(?:job title|designation|position|job position|post)\s*$", line) and i + 1 < len(lines):
            candidate = lines[i + 1].strip()
            if 3 <= len(candidate) <= 100:
                return candidate

    # A source filename is acceptable only when it contains a plausible role name.
    source = str(row.get("source_file", row.get("filename", "")) or "")
    stem = Path(source).stem
    stem = re.sub(r"^\d+[_ -]*", "", stem).replace("_", " ").replace("-", " ")
    stem = re.sub(r"\bBdjobs\.com.*$", "", stem, flags=re.I).strip(" ._")
    role_words = r"(?:engineer|officer|executive|manager|developer|analyst|assistant|specialist|technician|consultant|coordinator|operator|teacher|doctor|marketing|sales|accountant|designer|intern|representative|supervisor)"
    if 3 <= len(stem) <= 100 and re.search(role_words, stem, re.I):
        return stem
    return ""

def get_jobs():
    """Load the user's processed dataset; refuse the incomplete review artifact."""
    primary = ROOT / "data" / "processed" / "jobs.csv"
    fallback = ROOT / "artifacts" / "structured_jobs_complete.csv"
    if not fallback.exists():
        fallback = ROOT / "artifacts" / "structured_jobs_review.csv"
    path = primary if primary.exists() else fallback if fallback.exists() else None
    if path is None:
        return pd.DataFrame(), "No processed jobs.csv dataset was found."
    frame = pd.read_csv(path, low_memory=False).fillna("")
    # CSV parsers may rename repeated headers to name.1; remove duplicate bases.
    keep, seen = [], set()
    for column in frame.columns:
        base = re.sub(r"\.\d+$", "", str(column).strip()).casefold()
        if base in seen:
            continue
        seen.add(base)
        keep.append(column)
    frame = frame.loc[:, keep].copy().reset_index(drop=True)
    if "full_text" not in frame.columns:
        frame["full_text"] = ""
    if "job_title" not in frame.columns:
        frame["job_title"] = ""
    frame["job_title"] = frame.apply(recover_job_title, axis=1)
    # Exclude circulars without a verified designation before matching.
    frame = frame[frame["job_title"].astype(str).str.strip().ne("")].copy().reset_index(drop=True)
    edu_count = int(frame.get("education", pd.Series([""] * len(frame))).astype(str).str.strip().ne("").sum())
    skill_source = frame.get("skills_text", pd.Series([""] * len(frame))).astype(str).str.strip()
    if "required_skills" in frame.columns:
        skill_source = skill_source.where(skill_source.ne(""), frame["required_skills"].astype(str).str.strip())
    skill_count = int(skill_source.ne("").sum())
    if len(frame) and (edu_count == 0 or skill_count == 0):
        return pd.DataFrame(), (
            f"The available {path.name} has incomplete extraction: education found in "
            f"{edu_count}/{len(frame)} records and skills in {skill_count}/{len(frame)} records. "
            "Recommendations are paused to avoid misleading matches. Update the structured CSV "
            "using the revised parser; existing PDF files do not need to be re-downloaded."
        )
    return frame, None


def salary_for_display(cv_text, job_row, all_jobs, salary_model=None):
    score = float(job_row.get("matching_percentage", 0) or 0)
    if not salary_is_eligible(cv_text, job_row, score, min_match=40):
        return "Not eligible for salary estimate"
    comparable = comparable_salary_records(cv_text, job_row, all_jobs, min_match=40, min_skill_match=0.50)
    if len(comparable) < 3:
        return "Insufficient Salary Data"
    stats = salary_statistics(comparable)
    if stats.get("average") is None:
        return "Insufficient Salary Data"
    # Use the trained regressor only after role-comparable salary evidence exists,
    # and clamp it to the observed comparable range to prevent unrelated-role drift.
    prediction = predict_salary(salary_model, job_row) if salary_model is not None else None
    if prediction is not None:
        prediction = max(stats["minimum"], min(stats["maximum"], prediction))
    else:
        prediction = stats.get("median", stats["average"])
    return f"৳{prediction:,.0f}"


st.title("🎯 SkillMatch BD")
st.caption("CV Analysis • Job Matching • Salary Insights • Career Development")
uploaded = st.file_uploader("Upload your CV", type=["pdf", "doc", "docx", "html", "htm", "txt", "rtf", "odt",
     "jpg", "jpeg", "png", "webp", "bmp", "tif", "tiff"], key="skillmatch_cv_uploader")

def render_cv_loader(target, message):
    gif_file = ROOT / "app" / "assets" / "cv_loading.gif"
    if gif_file.exists():
        encoded = base64.b64encode(gif_file.read_bytes()).decode("ascii")
        image_html = f'<img src="data:image/gif;base64,{encoded}" alt="Loading" style="width:116px;height:116px;object-fit:contain;" />'
    else:
        image_html = '<div style="font-size:64px;animation:skillmatch-spin 1.4s linear infinite;">🎯</div>'
    target.markdown(
        """
        <style>
        @keyframes skillmatch-spin { to { transform: rotate(360deg); } }
        .skillmatch-loader {display:flex; flex-direction:column; align-items:center;
            justify-content:center; padding:22px 10px; gap:10px;}
        .skillmatch-loader-text {font-weight:600; font-size:14px; text-align:center;}
        .skillmatch-loader-sub {font-size:12px; opacity:.65; text-align:center;}
        </style>
        """
        + f'<div class="skillmatch-loader">{image_html}'
        + f'<div class="skillmatch-loader-text">{message}</div>'
        + '<div class="skillmatch-loader-sub">Extracting CV details and comparing eligible job circulars</div></div>',
        unsafe_allow_html=True,
    )


# Process only when the uploaded file content changes. This prevents stale
# results from a previous CV being shown after a new upload or a failed parse.
if uploaded is None:
    st.session_state.pop("skillmatch_results", None)
    st.session_state.pop("skillmatch_error", None)
    st.session_state.pop("skillmatch_active_cv_hash", None)
else:
    uploaded_bytes = uploaded.getvalue()
    current_cv_hash = hashlib.sha256(uploaded_bytes).hexdigest()
    previous_cv_hash = st.session_state.get("skillmatch_active_cv_hash")

    if current_cv_hash != previous_cv_hash:
        # Clear all previous-CV outputs immediately before processing the new CV.
        st.session_state.pop("skillmatch_results", None)
        st.session_state.pop("skillmatch_error", None)
        st.session_state["skillmatch_active_cv_hash"] = current_cv_hash

        loader = st.empty()
        render_cv_loader(loader, "Analyzing your CV…")
        try:
            cv_text = read_cv(uploaded)
            if len(cv_text.strip()) < 80:
                raise ValueError(
                    "Not enough readable text was extracted from this CV. "
                    "If it is a scanned PDF/image, install Tesseract OCR and try again."
                )

            profile = extract_cv_profile(cv_text)
            render_cv_loader(loader, "Checking job designations and eligibility…")
            jobs, dataset_issue = get_jobs()
            if dataset_issue:
                st.warning(dataset_issue)
            elif jobs.empty:
                st.warning("No job circulars with a verified designation are available.")
            else:
                render_cv_loader(loader, "Calculating your job matches…")
                results = rank_jobs(cv_text, jobs, top_k=len(jobs))

                # Never display empty or placeholder job designations.
                if not results.empty:
                    invalid_titles = {
                        "", "nan", "none", "null", "unknown", "not specified",
                        "job title needs review", "unspecified designation"
                    }
                    results = results[
                        ~results["job_title"].astype(str).str.strip().str.casefold().isin(invalid_titles)
                    ].copy().reset_index(drop=True)

                # Estimate salaries before final ordering so the highest salary appears first.
                # Collapse repeated designations, retaining the highest salary-supported row.
                if not results.empty:
                    results = results.copy()
                    results["_salary_display"] = results.apply(
                        lambda row: salary_for_display(cv_text, row, jobs, None), axis=1
                    )
                    results["_salary_numeric"] = results["_salary_display"].map(
                        lambda value: float(re.sub(r"[^0-9.]", "", str(value).replace(",", "")))
                        if re.search(r"\\d", str(value)) and "Insufficient" not in str(value)
                        and "Not eligible" not in str(value) else -1.0
                    )
                    results["_designation_key"] = (
                        results["job_title"].astype(str).str.casefold()
                        .str.replace(r"[^a-z0-9]+", " ", regex=True).str.strip()
                    )
                    results = results.sort_values(
                        ["_salary_numeric", "matching_percentage", "score_coverage"],
                        ascending=[False, False, False], kind="stable"
                    )
                    results = results.drop_duplicates("_designation_key", keep="first")
                    results = results.head(3).reset_index(drop=True)

                st.session_state["skillmatch_results"] = (cv_text, profile, results, jobs)
        except Exception as exc:
            # Store the current upload's error; do not leave previous CV results visible.
            st.session_state["skillmatch_error"] = str(exc)
        finally:
            loader.empty()

    if st.session_state.get("skillmatch_error"):
        st.error(f"CV analysis failed: {st.session_state['skillmatch_error']}")

if "skillmatch_results" in st.session_state:
    cv_text, profile, results, jobs = st.session_state["skillmatch_results"]
    salary_model = load_salary_model(str(ROOT / "models" / "salary_model.joblib"))
    if results.empty:
        st.info("No eligible job recommendations were found. The available circulars may have unmet or unverified education requirements.")
    else:
        st.subheader("Top 3 Job Position Recommendations")
        for index, (_, row) in enumerate(results.iterrows(), start=1):
            title = str(row.get("job_title", "") or "").strip()
            if not title:
                continue
            score = max(0.0, min(100.0, float(row.get("matching_percentage", 0) or 0)))
            salary = str(row.get("_salary_display") or salary_for_display(cv_text, row, jobs, salary_model))
            left, right = st.columns([3.6, 1.5])
            with left:
                st.markdown(f"**{index}. {title}**")
            with right:
                st.markdown(f"<div style='text-align:right;font-weight:600'>{salary}</div>", unsafe_allow_html=True)
            a, b = st.columns([3.6, 1.5])
            with a:
                st.caption("Estimated Match")
            with b:
                st.markdown(f"<div style='text-align:right;font-weight:600'>{score:.0f}% Match</div>", unsafe_allow_html=True)
            st.progress(score / 100)
            if row.get("education_eligible") is False:
                st.caption("Education requirement not met.")
            elif row.get("education_eligible") is None:
                st.caption("Education requirement could not be fully verified; salary estimate is withheld.")
            if index < min(3, len(results)):
                st.divider()

        st.divider()
        st.subheader("Skill Gap Analysis")
        skill_rows, cert_rows = aggregate_top_job_gaps(cv_text, results)
        if skill_rows:
            st.markdown("**Skills found in your CV**")
            found_skills = [item for item in skill_rows if item["status"] == "Found"]
            missing_skills = [item for item in skill_rows if item["status"] != "Found"]
            if found_skills:
                for item in found_skills:
                    st.success(f"{item['requirement']} — Found")
                    st.caption("Required for: " + ", ".join(item["required_for"]))
            else:
                st.info("No exact required skills were found in the CV.")
            st.markdown("**Skills you need to gain**")
            if missing_skills:
                for item in missing_skills:
                    st.error(f"{item['requirement']} — Need to Gain")
                    st.caption("Required for: " + ", ".join(item["required_for"]))
            else:
                st.success("No missing required skills in the recommended jobs.")
        else:
            st.info("No explicit skill requirements were identified in the top three circulars.")

        st.divider()
        st.subheader("Certification Recommendation")
        if cert_rows:
            st.markdown("**Certifications found in your CV**")
            found_certs = [item for item in cert_rows if item["status"] == "Found"]
            missing_certs = [item for item in cert_rows if item["status"] != "Found"]
            for item in found_certs:
                cert = item["requirement"]
                label = CERT_LABELS.get(cert.lower(), cert.upper() if len(cert) <= 8 else cert.title())
                st.success(f"{label} — Found")
                st.caption("Required for: " + ", ".join(item["required_for"]))
            st.markdown("**Certifications you may need to gain**")
            for item in missing_certs:
                cert = item["requirement"]
                label = CERT_LABELS.get(cert.lower(), cert.upper() if len(cert) <= 8 else cert.title())
                st.error(f"{label} — Need to Gain")
                st.caption("Required for: " + ", ".join(item["required_for"]))
        else:
            st.info("No specific certification requirements were identified in the top three circulars.")
