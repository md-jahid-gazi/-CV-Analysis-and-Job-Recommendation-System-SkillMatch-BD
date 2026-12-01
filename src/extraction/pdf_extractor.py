from pathlib import Path
import json, hashlib
import fitz
from .job_parser import parse_job_text


def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()


def _ocr_page(page):
    import pytesseract
    from PIL import Image
    import io
    pix=page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
    return pytesseract.image_to_string(Image.open(io.BytesIO(pix.tobytes('png'))),lang='eng+ben')


def extract_pdf(path, use_ocr=True):
    path=Path(path); doc=fitz.open(path); pages=[]
    try:
        for i,p in enumerate(doc):
            text=p.get_text('text') or ''; ocr_used=False
            if use_ocr and len(text.strip())<35:
                try:
                    ocr=_ocr_page(p)
                    if len(ocr.strip())>len(text.strip()): text=ocr; ocr_used=True
                except Exception:
                    pass
            pages.append({'page':i+1,'text':text,'ocr_used':ocr_used})
    finally:
        doc.close()
    full='\n'.join(x['text'] for x in pages).strip()
    return {'source_file':path.name,'source_path':str(path),'source_sha256':sha256(path),'page_count':len(pages),'pages':pages,'full_text':full,'needs_ocr':not bool(full),'ocr_used':any(x['ocr_used'] for x in pages)}


def parse_fields(raw):
    parsed=parse_job_text(raw.get('full_text',''))
    parsed.update({'source_file':raw.get('source_file',''),'source_sha256':raw.get('source_sha256',''),
                   'page_count':raw.get('page_count',0),'ocr_used':raw.get('ocr_used',False),
                   'extraction_status':'extracted' if raw.get('full_text','').strip() else 'empty_or_ocr_required'})
    return parsed


def extract_folder(folder,output,manifest='data/processed/pdf_manifest.json'):
    folder=Path(folder); out=Path(output); out.parent.mkdir(parents=True,exist_ok=True)
    old={}; mp=Path(manifest)
    if mp.exists():
        try: old={x['source_file']:x['source_sha256'] for x in json.loads(mp.read_text(encoding='utf-8'))}
        except Exception: old={}
    records=[]
    if out.exists():
        for line in out.read_text(encoding='utf-8').splitlines():
            try:
                r=json.loads(line); records.append(r)
            except Exception: pass
    byname={r['source_file']:r for r in records}; changed=0
    for pdf in sorted(folder.rglob('*.pdf')):
        digest=sha256(pdf)
        if old.get(pdf.name)==digest and pdf.name in byname: continue
        raw=extract_pdf(pdf); byname[pdf.name]=parse_fields(raw); changed+=1
    records=list(byname.values())
    with out.open('w',encoding='utf-8') as f:
        for r in records: f.write(json.dumps(r,ensure_ascii=False)+'\n')
    mp.parent.mkdir(parents=True,exist_ok=True)
    mp.write_text(json.dumps([{'source_file':r['source_file'],'source_sha256':r['source_sha256']} for r in records],ensure_ascii=False,indent=2),encoding='utf-8')
    return records,changed
