import argparse
from pathlib import Path
import pandas as pd
from src.extraction.pdf_extractor import extract_folder

def main():
 p=argparse.ArgumentParser(description='Incrementally scan job circular PDFs')
 p.add_argument('--input',default='data/job_pdfs');p.add_argument('--output',default='data/processed/jobs.jsonl');a=p.parse_args()
 rows,changed=extract_folder(a.input,a.output);csv=Path(a.output).with_suffix('.csv')
 pd.DataFrame(rows).to_csv(csv,index=False,encoding='utf-8-sig')
 print(f'Total indexed PDFs: {len(rows)} | New/changed processed: {changed} | CSV: {csv}')
 print('OCR used:',sum(bool(x.get('ocr_used')) for x in rows),'| Empty/needs review:',sum(x.get('extraction_status')!='extracted' for x in rows))
if __name__=='__main__':main()
