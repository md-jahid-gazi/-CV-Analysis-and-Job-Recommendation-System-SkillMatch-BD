"""Incrementally import job CSV records and classify education clauses.

Ambiguous rules enter PENDING_REVIEW. Existing reviewed records are not
silently overwritten on re-import; duplicate keys are skipped.
"""
from pathlib import Path
import argparse, hashlib, sqlite3, json
import pandas as pd
from src.education.job_education_parser import parse_job_education
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'data/reference/education_reference.db'
def first(row,names):
 for n in names:
  v=row.get(n,'')
  if pd.notna(v) and str(v).strip(): return str(v).strip()
 return ''
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('--db',default=str(DB)); a=ap.parse_args()
 frame=pd.read_csv(a.csv).fillna(''); db=Path(a.db); db.parent.mkdir(parents=True,exist_ok=True)
 added=skipped=0
 with sqlite3.connect(db) as con:
  con.execute("""CREATE TABLE IF NOT EXISTS imported_jobs (job_key TEXT PRIMARY KEY, job_title TEXT, company TEXT, education_requirement TEXT, rule_type TEXT, required_levels TEXT, required_subject_families TEXT, review_status TEXT DEFAULT 'PENDING_REVIEW', source_file TEXT, imported_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
  for _,r in frame.iterrows():
   title=first(r,['job_title','designation','title']); company=first(r,['company','company_name']); edu=first(r,['education_requirement','education','educational_qualification','qualification'])
   source=first(r,['source_file','filename','url'])
   key=hashlib.sha256('|'.join([title.casefold(),company.casefold(),edu.casefold(),source.casefold()]).encode()).hexdigest()
   parsed=parse_job_education(edu)
   status='PENDING_REVIEW' if parsed['needs_review'] else 'AUTO_RULE_CANDIDATE'
   cur=con.execute('INSERT OR IGNORE INTO imported_jobs(job_key,job_title,company,education_requirement,rule_type,required_levels,required_subject_families,review_status,source_file) VALUES(?,?,?,?,?,?,?,?,?)',(key,title,company,edu,parsed['rule_type'],json.dumps(parsed['required_levels']),json.dumps(parsed['required_subject_families']),status,source))
   if cur.rowcount: added+=1
   else: skipped+=1
  con.commit()
 print(f'Import complete. Added: {added}; duplicate/already imported: {skipped}; total input: {len(frame)}')
if __name__=='__main__': main()
