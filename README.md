# SkillMatchBD

### AI-Powered CV Analysis, Career Path & Job Recommendation System for Bangladesh

## Academic Project Information

**Project Title:** SkillMatchBD: An AI-Powered CV Analysis and Job Recommendation System  
**Student:** Md. Jahid Gazi  
**Student ID:** 1000128068  
**Training:** Advanced Training on Semiconductor and ICT Technology — SICIP Batch 2

---

SkillMatchBD is an AI-assisted career guidance and job-matching platform. A user uploads a CV, and the system reads the candidate's profile to identify suitable job designations, compare qualifications with Bangladesh job circulars, estimate salary ranges when reliable data is available, and explain what the candidate should learn or earn next.

The goal is not only to find jobs that match a CV today. SkillMatchBD is also designed to show candidates **what they can improve to qualify for better job opportunities**.

---

## Project Overview

**Input:** Candidate CV (PDF; other formats depend on the configured parser)

**Output:**

1. **CV Profile Analysis** — education, subject/discipline, skills, certifications, experience, projects and relevant information extracted from the CV.
2. **Recommended Job Designations** — ranked job titles based on the candidate's CV and available job circulars.
3. **Salary Insights** — estimated salary range for a recommended designation when sufficient, comparable salary data is available.
4. **Skills Gap Analysis** — skills the candidate already has, skills required by target roles, and skills they should gain.
5. **Certification Recommendations** — relevant certifications that may help close identified gaps or strengthen the candidate's profile for a target designation.
6. **Career Improvement Guidance** — a practical learning and certification roadmap based on the difference between the candidate's current profile and the requirements of selected roles.

> Salary figures are estimates, not guaranteed offers. A match score is an evidence-based relevance score, not the probability of being hired. The system must not invent missing CV information, job requirements, certifications or salary data.

---

## How It Works

```text
                Candidate uploads CV
                         |
                         v
                 CV text extraction
                         |
                         v
             Candidate profile analysis
       Education | Skills | Experience | Certificates
                         |
                         v
           Compare profile with job circulars
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
        Job ranking   Skills gap   Qualification
        & designation analysis     / certificate gap
             |           |           |
             v           +-----+-----+
       Salary insights         |
       (if data allows)        v
                    Recommended skills &
                    certification roadmap
                         |
                         v
                 Candidate dashboard
```

### Main analysis stages

- **CV parsing:** Extract candidate information from the uploaded CV.
- **Job data extraction:** Read locally supplied Bangladesh job circular PDFs and structure job requirements.
- **Normalization:** Standardize education terms, skill names, certifications, job titles and experience information.
- **Job recommendations:** Compare the candidate profile with available job circulars and identify relevant opportunities.
- **Salary analysis:** Estimate salary only when actual, relevant salary records are sufficient.
- **Gap analysis:** Identify missing or weakly evidenced skills and certifications for selected target designations.
- **Career recommendations:** Suggest relevant learning areas and certifications linked to the target role requirements.

---

## Key Features

| Feature | Description |
|---|---|
| CV data extraction | Reads education, subject, skills, certifications, experience, projects and other CV evidence |
| Job circular extraction | Extracts job title, organization, location, salary, education, skills, experience and requirements from PDF circulars |
| Designation recommendation | Ranks suitable job titles using candidate profile evidence |
| Salary insights | Provides a data-supported salary estimate when eligible and sufficient comparable records exist |
| Skills gap analysis | Shows matched skills and skills to gain for selected roles |
| Certification guidance | Recommends relevant certifications based on job requirements and candidate gaps |
| Career roadmap | Organizes suggested skills and certifications around target designations |
| Experiment tracking | Uses MLflow to record supported model and retrieval experiments |

---

## Salary Estimation

Salary insights are intended to be based on actual salary information extracted from job circulars.

The system should:

- Parse explicit salary text and numeric salary ranges.
- Avoid converting terms such as “Negotiable” into invented numeric values.
- Use comparable salary-bearing records for estimation.
- Apply the application's configured recommendation and data-quality checks before showing salary information.
- Display **Insufficient Salary Data** when the available records do not support a reliable estimate.
- Clearly label salary output as an estimate rather than a guaranteed salary.

The project update notes describe evaluating Random Forest and ExtraTrees regression models using holdout MAE, RMSE and R². Only report these metrics after the corresponding training and evaluation have actually been run on the current dataset.

---

## Skills Gap & Certification Recommendation

For each recommended designation, SkillMatchBD is intended to generate a role-specific development analysis:

**Already matched**
- Skills and certifications evidenced in the candidate's CV and found in the job requirements.

**Skills to gain**
- Required or preferred skills not found in the CV.
- Skills grouped by target designation where possible.
- Learning priorities based on the frequency and importance of requirements in relevant circulars.

**Recommended certifications**
- Certifications explicitly required or preferred by relevant job circulars.
- Additional certifications only when they have a clear, documented relationship to the target role or identified skill gap.
- The system should explain which skill or requirement each recommendation supports.

Certification suggestions are guidance, not a claim that a certificate is mandatory unless the source circular says so. Do not recommend a certification merely because it is popular; connect it to the target role's requirements.

---

## Machine Learning & NLP Approach

The project uses a staged approach:

- **PDF text extraction / OCR:** Extract text from digital and scanned job circulars.
- **Text preprocessing:** Clean and normalize extracted CV and job text.
- **Skill taxonomy:** Map recognized aliases to canonical skill and certification names.
- **Information retrieval baseline:** TF-IDF vectorization and cosine similarity for text-based CV/job relevance.
- **Salary regression:** Explore Random Forest and ExtraTrees using actual salary-bearing records, subject to minimum data requirements.
- **Supervised relevance model:** An optional classifier can be trained from human-reviewed CV/job pairs when enough labeled examples are available.
- **MLflow:** Track experiment parameters, metrics and run history.

The TF-IDF retrieval baseline is not the same as a trained supervised classifier. Any future transformer-based semantic model should be described as future work until implemented and evaluated.

### Human-reviewed matching data

For supervised relevance training, the project uses this CSV schema:

```csv
cv_text,job_text,label
```

- `1` = relevant match
- `0` = not a relevant match

Labels must be reviewed by a human. The project training notes recommend at least 50 labeled pairs with both classes and 200 or more for a stronger initial dataset. Avoid using synthetic or repeated examples as the sole basis for production performance claims.

---

## Technology Stack

- **Language:** Python
- **Application:** Streamlit
- **NLP / ML:** scikit-learn, TF-IDF, cosine similarity; additional models where implemented
- **Data processing:** pandas, NumPy
- **PDF processing:** project-configured PDF extraction tools and optional Tesseract OCR
- **Experiment tracking:** MLflow
- **Model/data artifacts:** joblib and project-managed data files
- **Environment:** Python virtual environment; WSL/Ubuntu supported by the project workflow
- **Containerization:** Docker configuration is included in the repository; verify a successful build and run in your environment before claiming deployment is complete

---

## Project Structure

```text
SkillMatch-BD/
├── app/
│   └── app.py
├── data/
│   ├── job_pdfs/             # Local/private job circular PDFs
│   ├── processed/            # Generated structured data
│   └── reference/            # Education reference workbook
├── models/                   # Locally generated model files
├── artifacts/                # Local outputs and reports
├── mlruns/                   # MLflow tracking store
├── notebooks/
│   └── SkillMatch_BD.ipynb
├── scripts/
│   ├── rebuild_structured_dataset.py
│   ├── repair_structured_database.py
│   ├── build_education_database.py
│   └── import_jobs.py
├── src/
│   ├── extraction/
│   ├── education/
│   ├── matching/
│   ├── salary/
│   └── cv_parser.py
├── tests/
├── Dockerfile
├── requirements.txt
└── README.md
```

The exact files may vary by project version. Keep private datasets, local model outputs and runtime databases out of the public repository.

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/SkillMatch-BD.git
cd SkillMatch-BD
```

Replace the URL with the actual public repository URL.

### 2. Create and activate a virtual environment

A virtual environment keeps this project's Python packages separate from other projects.

**Windows (PowerShell):**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this command for the current terminal session, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

**Ubuntu / WSL:**

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip
python3 -m venv .venv
source .venv/bin/activate
```

When the environment is active, your terminal normally displays `(.venv)`.

To leave the virtual environment:

```bash
deactivate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

For scanned PDF OCR, install Tesseract and the language packs required by your input documents. On Ubuntu, for English and Bangla:

```bash
sudo apt install -y tesseract-ocr tesseract-ocr-eng tesseract-ocr-ben
```

### 4. Create the data folder and add job circular PDFs

Create the required folder from the project root.

**Windows (PowerShell):**

```powershell
New-Item -ItemType Directory -Force -Path data\job_pdfs
```

**Ubuntu / WSL:**

```bash
mkdir -p data/job_pdfs
```

Download the required job circular PDF files from **xxxxxxxxx.com**. Save or copy the downloaded PDF files into:

```text
data/job_pdfs/
```

Example folder layout:

```text
data/
└── job_pdfs/
    ├── job_circular_01.pdf
    ├── job_circular_02.pdf
    └── job_circular_03.pdf
```

Use the actual PDF files downloaded from the source website; the example filenames above are illustrative. If the source website changes, update the download source accordingly.

Do not upload private CVs or original circular collections to GitHub.

### 5. Build / refresh structured job data

```bash
python scripts/rebuild_structured_dataset.py --pdf-dir data/job_pdfs
```

Optional OCR:

```bash
python scripts/rebuild_structured_dataset.py --pdf-dir data/job_pdfs --ocr
```

Expected processed outputs include:

```text
data/processed/jobs.csv
data/processed/jobs.jsonl
data/processed/rebuild_manifest.json
```

Review extraction quality and records marked for review before relying on recommendations.

### 6. Build the education reference database

```bash
python scripts/build_education_database.py
```

Import structured job records:

```bash
python scripts/import_jobs.py data/processed/jobs.csv
```

Review records marked `PENDING_REVIEW`; do not automatically approve ambiguous education clauses.

### 7. Run tests

```bash
python -m compileall -q src app scripts tests
python -m pytest -q
```

### 8. Launch the application

```bash
streamlit run app/app.py
```

Open the local Streamlit URL shown in the terminal (normally `http://localhost:8501`).

---

## MLflow Experiment Tracking

The project uses MLflow to record experiment configurations and results. A local SQLite tracking store may be configured as follows:

```python
mlflow.set_tracking_uri(
    "sqlite:////absolute/path/to/SkillMatch-BD/mlruns/mlflow.db"
)
```

Start the UI using the tracking URI configured for your environment:

```bash
mlflow ui --backend-store-uri sqlite:////absolute/path/to/SkillMatch-BD/mlruns/mlflow.db --host 0.0.0.0 --port 5000
```

Open `http://localhost:5000`.

Keep MLflow results reproducible: compare model configurations using the same dataset snapshot and evaluation protocol. Do not invent metrics, run IDs or experiment screenshots.

---

## Docker

Build the image from the repository root:

```bash
docker build -t skillmatchbd .
```

Run the application:

```bash
docker run --rm -p 8501:8501 skillmatchbd
```

Then open `http://localhost:8501`.

The example commands assume the repository's Dockerfile is configured to run Streamlit on port `8501`. Verify the build, container logs, data access and CV upload flow in your environment.

---

## Data Privacy

CVs contain personal information. The public repository must not include:

- Candidate CVs or extracted personal data
- Private job circular PDF collections
- `.venv/` or other virtual environments
- Local SQLite databases and MLflow stores unless intentionally sanitized for publication
- API keys, passwords, tokens or secrets
- Private model files or generated artifacts unless they are explicitly intended for public distribution

Use `.gitignore` to exclude private and generated files. Share only synthetic or anonymized sample data that is clearly identified as such.

---

## Current Development Status

SkillMatchBD is being developed as an integrated CV-to-career recommendation system. The project includes a PDF/CV extraction workflow, a TF-IDF retrieval baseline, job recommendation components, salary-analysis components and a Streamlit application structure.

The complete target experience is:

- Upload a CV.
- Read and summarize the candidate's profile.
- Recommend suitable job designations.
- Show relevant job requirements and supporting CV evidence.
- Estimate salary only when sufficient reliable data is available.
- Identify skills the candidate should gain.
- Recommend role-relevant certifications and explain why they are useful.
- Present a practical improvement roadmap for selected career targets.

Some capabilities may depend on the current local dataset, model artifacts and completed integration. Update this section with verified implementation status as development progresses. Do not describe planned functionality as completed.

### Known evaluation caution

A small 24-pair TF-IDF pilot evaluation was previously performed using synthetic CV profiles and summarized online job descriptions. Because the sample is small and repeated CV/job entities may occur across folds, those results are preliminary only. They must not be presented as production accuracy or proof of real-world hiring outcomes. A larger, human-reviewed and independently split dataset is required for robust evaluation.

---

## Limitations

- PDF layouts and scan quality vary, which can affect extraction.
- OCR may introduce errors in scanned documents.
- Rule-based parsing and skill dictionaries may miss unfamiliar terms.
- Education equivalence and ambiguous requirements may need human review.
- TF-IDF is based on lexical similarity and may not fully capture semantic meaning, especially across Bangla and English.
- Salary estimates depend on the coverage, accuracy and comparability of real salary records.
- Certification recommendations depend on the quality of job requirement data and the maintained certification knowledge base.
- The system supports career decisions but does not guarantee employment or salary outcomes.

---

## Future Improvements

- Expand human-reviewed CV/job relevance data.
- Evaluate using independent CV- and job-grouped test splits.
- Improve Bangla-English semantic matching.
- Explore multilingual transformer models when sufficient training data is available.
- Improve skill, certification and designation knowledge bases.
- Add certification-provider details, prerequisites and learning pathways.
- Improve salary model calibration and regional/industry comparisons.
- Add feedback from users to improve recommendation relevance.
- Strengthen model explainability and data-quality monitoring.

---

## Disclaimer

SkillMatchBD is an academic and technical decision-support project. Job recommendations, skill-gap analysis, certification suggestions and salary insights are based on available CV and job-circular evidence. Users should verify the original job circular and certification details before making career or financial decisions.
