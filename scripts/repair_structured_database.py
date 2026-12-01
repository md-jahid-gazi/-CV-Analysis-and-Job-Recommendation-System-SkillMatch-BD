"""Repair missing structured job fields using existing source PDFs (no OCR).

Usage:
  python scripts/repair_structured_database.py \
    --csv artifacts/structured_jobs_review.csv \
    --pdf-dir data/job_pdfs \
    --output artifacts/structured_jobs_repaired.csv

Only rows with missing fields are opened. Existing non-empty values are preserved.
The script uses PyMuPDF text extraction only; it does not invoke OCR or download files.
"""
from __future__ import annotations
import argparse, re
from pathlib import Path
import pandas as pd
import fitz
from src.extraction.job_parser import parse_job_text

ID_RE = re.compile(r"(?:ID|id)[_ -]?(\d{6,})", re.I)

def clean_company_from_filename(source_file: str, job_title: str) -> str:
    name = Path(str(source_file)).stem
    name = re.sub(r"^\d+_", "", name)
    name = re.split(r"\s+Bdjobs\.com_ID", name, maxsplit=1, flags=re.I)[0].strip()
    title = str(job_title or "").strip()
    if title and name.casefold().startswith(title.casefold()):
        name = name[len(title):].strip(" _-–—|.")
    return name or ""

def extract_pdf_text(path: Path) -> str:
    with fitz.open(path) as doc:
        return "\n".join(page.get_text("text") or "" for page in doc)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--csv',default='artifacts/structured_jobs_review.csv')
    ap.add_argument('--pdf-dir',default='data/job_pdfs')
    ap.add_argument('--output',default='artifacts/structured_jobs_repaired.csv')
    args=ap.parse_args()
    df=pd.read_csv(args.csv).fillna('')
    for col in ['company','location','salary_text','experience','education','skills_text','required_skills','required_certifications','employment_type','application_deadline']:
        if col not in df: df[col]=''
    # Company is recoverable from the existing source filename; no PDF read required.
    for i,row in df.iterrows():
        if not str(row.get('company','')).strip():
            df.at[i,'company']=clean_company_from_filename(row.get('source_file',''),row.get('job_title',''))
    pdf_root=Path(args.pdf_dir)
    indexed={p.name:p for p in pdf_root.rglob('*.pdf')} if pdf_root.exists() else {}
    scanned=0; updated=0; unavailable=0
    for i,row in df.iterrows():
        missing=[k for k in ('location','education','skills_text') if not str(row.get(k,'')).strip()]
        if not missing: continue
        source=str(row.get('source_file','')).strip()
        pdf=indexed.get(source)
        if pdf is None:
            unavailable+=1; continue
        try:
            parsed=parse_job_text(extract_pdf_text(pdf)); scanned+=1
        except Exception:
            continue
        changed=False
        for key in missing:
            value=parsed.get(key,'')
            if isinstance(value,list): value='; '.join(value)
            if value and str(value).strip(): df.at[i,key]=value; changed=True
        for key in ('required_skills','required_certifications','employment_type','application_deadline'):
            if key in parsed and parsed[key] and not str(row.get(key,'')).strip():
                val=parsed[key]
                df.at[i,key]='; '.join(val) if isinstance(val,list) else val
                changed=True
        if changed: updated+=1
    out=Path(args.output); out.parent.mkdir(parents=True,exist_ok=True)
    df.to_csv(out,index=False,encoding='utf-8-sig')
    print(f'Records: {len(df)} | Company filled from filenames: {int(df.company.astype(str).str.strip().ne("").sum())}')
    print(f'PDFs opened (text extraction only): {scanned} | Rows enriched: {updated} | Source PDFs unavailable: {unavailable}')
    for key in ('job_title','company','location','salary_text','experience','education','skills_text'):
        count=int(df[key].astype(str).str.strip().ne('').sum())
        print(f'{key}: {count}/{len(df)}')
    print(f'Output: {out}')
if __name__=='__main__': main()
