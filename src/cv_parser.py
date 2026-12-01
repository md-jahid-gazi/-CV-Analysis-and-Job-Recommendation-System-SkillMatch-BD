"""CV text extraction and lightweight profile parsing for SkillMatch BD."""
import io, re, os, subprocess, tempfile
from pathlib import Path
import fitz
from docx import Document

SKILLS = [
    "python","java","c++","sql","excel","networking","linux","windows server","autocad",
    "matlab","docker","aws","azure","cybersecurity","ccna","power bi","machine learning",
    "deep learning","communication","management","javascript","react","accounting","sales",
    "marketing","powershell","mikrotik","cisco","vmware","microsoft 365","active directory",
    "technical support","system administration","troubleshooting","figma","ui/ux","html",
    "css","prototyping","usability testing","পাইথন","নেটওয়ার্কিং","লিনাক্স","ম্যাটল্যাব"
]
CERTIFICATIONS = [
    "CCNA","CompTIA Security+","AZ-900","AZ-104","RHCSA","AWS Solutions Architect",
    "PMP","CISSP","CISA","MTCNA","MTCRE"
]

def _ocr_image(image):
    try:
        import pytesseract
        from PIL import Image
        return pytesseract.image_to_string(Image.open(io.BytesIO(image)), lang="eng+ben")
    except Exception as exc:
        raise RuntimeError("OCR requires Tesseract with English and Bangla language packs. Run setup_linux.sh.") from exc


def _docx_text(data):
    """Extract DOCX paragraphs, tables, headers and footers with fallback."""
    try:
        doc = Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    parts.append(" | ".join(cells))
        for section in doc.sections:
            for area in (section.header, section.footer):
                parts.extend(p.text for p in area.paragraphs if p.text.strip())
                for table in area.tables:
                    for row in table.rows:
                        parts.append(" | ".join(c.text for c in row.cells if c.text.strip()))
        result = "\n".join(parts).strip()
        if len(result) < 30:
            try:
                import docx2txt
                result = (docx2txt.process(io.BytesIO(data)) or "").strip()
            except Exception:
                pass
        return result
    except Exception as exc:
        raise ValueError("DOCX could not be read; it may be damaged or password-protected.") from exc


def _convert_legacy_doc(data):
    with tempfile.TemporaryDirectory(prefix="skillmatch_doc_") as tmp:
        source = Path(tmp) / "input.doc"
        source.write_bytes(data)
        outdir = Path(tmp) / "out"
        outdir.mkdir()
        for binary in ("libreoffice", "soffice"):
            try:
                subprocess.run([binary, "--headless", "--convert-to", "txt:Text",
                                "--outdir", str(outdir), str(source)],
                               check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
                target = outdir / "input.txt"
                if target.exists():
                    return target.read_text(encoding="utf-8", errors="ignore")
            except (FileNotFoundError, subprocess.SubprocessError):
                continue
        raise RuntimeError("Legacy .DOC requires LibreOffice. Run setup_linux.sh or save as .DOCX.")


def read_cv(upload):
    """Extract text from common CV formats; OCR only sparse PDF pages."""
    name = str(getattr(upload, "name", "uploaded_file")).lower()
    data = upload.getvalue() if hasattr(upload, "getvalue") else upload.read()
    suffix = Path(name).suffix.lower()

    if suffix == ".pdf":
        output = []
        with fitz.open(stream=data, filetype="pdf") as doc:
            for page in doc:
                text = page.get_text("text").strip()
                if len(text) >= 25:
                    output.append(text)
                else:
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                    output.append(_ocr_image(pix.tobytes("png")))
        return "\n".join(output).strip()
    if suffix == ".docx":
        return _docx_text(data)
    if suffix == ".doc":
        return _convert_legacy_doc(data)
    if suffix in (".html", ".htm"):
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(data, "lxml")
        for node in soup(["script", "style", "noscript", "svg"]):
            node.decompose()
        return soup.get_text(" ", strip=True)
    if suffix in (".txt", ".text"):
        return data.decode("utf-8-sig", errors="ignore")
    if suffix == ".rtf":
        from striprtf.striprtf import rtf_to_text
        return rtf_to_text(data.decode("utf-8", errors="ignore"))
    if suffix == ".odt":
        from odf.opendocument import load
        from odf import text as odf_text, teletype
        doc = load(io.BytesIO(data))
        return "\n".join(teletype.extractText(node) for node in doc.getElementsByType(odf_text.P))
    if suffix in (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"):
        return _ocr_image(data)
    raise ValueError("Unsupported CV format. Supported: PDF, DOC, DOCX, HTML, HTM, TXT, RTF, ODT, JPG, PNG, WEBP, BMP, TIFF.")


def detect_language(text):
    bn = len(re.findall(r"[\u0980-\u09FF]", text))
    en = len(re.findall(r"[A-Za-z]", text))
    return "Bangla" if bn > en else "English"

def extract_cv_profile(text):
    low = text.casefold()
    skills = [s for s in SKILLS if s.casefold() in low]
    certs = [c for c in CERTIFICATIONS if c.casefold() in low]
    years = [int(x) for x in re.findall(r"(\d+)\s*(?:\+\s*)?(?:years?|yrs?)", low)]
    return {
        "language": detect_language(text),
        "skills": sorted(set(skills), key=str.casefold),
        "certifications": sorted(set(certs)),
        "experience_years": max(years) if years else None,
        "text": text,
    }
