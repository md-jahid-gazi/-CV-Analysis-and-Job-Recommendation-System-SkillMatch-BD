"""Rebuild/enrich the structured job dataset from the user's existing PDF collection.

No PDFs are downloaded. Text extraction uses PyMuPDF. OCR is opt-in (--ocr).
The output records both extracted values and extraction provenance/status.
"""
from __future__ import annotations
import argparse, csv, hashlib, json
from pathlib import Path
import pandas as pd
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.extraction.pdf_extractor import extract_pdf
from src.extraction.job_parser import parse_job_text

FIELDS = [
    "job_title", "company", "company_address", "industry", "location",
    "salary_text", "experience", "experience_min_years", "age_requirement",
    "education", "education_level", "education_subject", "education_requirement",
    "required_skills", "preferred_skills", "required_certifications",
    "preferred_certifications", "employment_type", "application_deadline",
    "vacancy", "published_date", "responsibilities_text", "requirements_text",
    "certification_status", "education_status", "job_title_source", "needs_review",
]

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf-dir", default="data/job_pdfs")
    ap.add_argument("--existing-csv", default="artifacts/structured_jobs_review.csv")
    ap.add_argument("--output-csv", default="data/processed/jobs.csv")
    ap.add_argument("--output-jsonl", default="data/processed/jobs.jsonl")
    ap.add_argument("--manifest", default="data/processed/rebuild_manifest.json")
    ap.add_argument("--ocr", action="store_true", help="Enable OCR for pages with no extractable text (requires Tesseract + pytesseract).")
    ap.add_argument("--force", action="store_true", help="Re-extract all PDFs even if hash manifest says unchanged.")
    args = ap.parse_args()

    pdf_root = Path(args.pdf_dir)
    if not pdf_root.exists():
        raise SystemExit(f"PDF folder not found: {pdf_root}. Set --pdf-dir to your existing PDF folder.")
    existing = {}
    cached_jsonl = {}
    cache_path = Path(args.output_jsonl)
    if cache_path.exists():
        for line in cache_path.read_text(encoding="utf-8").splitlines():
            try:
                item = json.loads(line)
                cached_jsonl[item.get("source_file", "")] = item
            except Exception:
                pass
    old_csv = Path(args.existing_csv)
    if old_csv.exists():
        for row in pd.read_csv(old_csv).fillna("").to_dict("records"):
            existing[str(row.get("source_file", ""))] = row

    manifest_path = Path(args.manifest)
    old_manifest = {}
    if manifest_path.exists():
        try:
            old_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            old_manifest = {}
    rows, new_manifest = [], {}
    scanned = 0
    for pdf in sorted(pdf_root.rglob("*.pdf")):
        file_hash = digest(pdf)
        new_manifest[pdf.name] = file_hash
        prior = {**cached_jsonl.get(pdf.name, {}), **existing.get(pdf.name, {})}
        cached_record = cached_jsonl.get(pdf.name, {})
        cache_is_current = (
            cached_record.get("source_sha256") == file_hash
            and bool(cached_record.get("_full_text", "").strip())
        )
        if not args.force and cache_is_current:
            # Reuse the previously extracted full text even if an earlier run
            # failed while exporting CSV before writing the manifest.
            record = cached_record
        else:
            raw = extract_pdf(pdf, use_ocr=args.ocr)
            parsed = parse_job_text(raw.get("full_text", ""))
            record = {
                **prior, **{k: v for k, v in parsed.items() if k != "full_text"},
                "source_file": pdf.name, "source_path": str(pdf),
                "source_sha256": file_hash, "page_count": raw.get("page_count", 0),
                "ocr_used": raw.get("ocr_used", False),
                "extraction_status": "extracted" if raw.get("full_text", "").strip() else "empty_or_ocr_required",
                "_full_text": raw.get("full_text", ""),
            }
            if not str(record.get("company", "")).strip():
                stem = pdf.stem
                stem = __import__("re").sub(r"^\d+_", "", stem)
                stem = __import__("re").split(r"\s+Bdjobs\.com_ID", stem, maxsplit=1, flags=__import__("re").I)[0].strip()
                title = str(record.get("job_title", "")).strip()
                if title and stem.casefold().startswith(title.casefold()):
                    stem = stem[len(title):].strip(" _-–—|.")
                if stem:
                    record["company"] = stem
                    record["company_source"] = "filename_heuristic"
            scanned += 1
        # Preserve all parsed source text in JSONL; CSV remains compact.
        rows.append(record)

    out_jsonl = Path(args.output_jsonl); out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with out_jsonl.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    out_csv = Path(args.output_csv); out_csv.parent.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(rows)
    if "_full_text" in frame:
        frame = frame.drop(columns=["_full_text"])
    # QUOTE_ALL + escapechar safely handles commas, quotes, newlines and other
    # punctuation found in extracted PDF text. This also avoids the previous
    # _csv.Error: need to escape, but no escapechar set failure.
    frame.to_csv(
        out_csv,
        index=False,
        encoding="utf-8-sig",
        quoting=csv.QUOTE_ALL,
        escapechar="\\",
        doublequote=True,
        lineterminator="\n",
    )
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(new_manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"PDFs found: {len(rows)} | Newly extracted: {scanned} | OCR enabled: {args.ocr}")
    for col in FIELDS:
        if col in frame:
            n = int(frame[col].apply(lambda x: bool(str(x).strip()) if not isinstance(x, (list, dict)) else bool(x)).sum())
            print(f"{col}: {n}/{len(frame)}")
    print(f"CSV: {out_csv} | JSONL: {out_jsonl}")
    print("Empty source fields remain blank; no values are invented.")

if __name__ == "__main__":
    main()
