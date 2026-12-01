"""Create/update SkillMatch BD education reference SQLite database from Excel."""
from pathlib import Path
import sqlite3, argparse
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
DEFAULT_XLSX=ROOT/'data/reference/BNQF_Job_Education_Matching_Reference.xlsx'
DEFAULT_DB=ROOT/'data/reference/education_reference.db'
TABLES={
 'BNQF_Levels':'bnqf_levels', 'Qualification_Aliases':'qualification_aliases',
 'Subject_Families':'subject_families', 'Job_Education_Rules':'job_education_rules',
 'Matching_Rules':'matching_rules', 'Sources_Notes':'sources_notes'
}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--xlsx',default=str(DEFAULT_XLSX)); ap.add_argument('--db',default=str(DEFAULT_DB)); a=ap.parse_args()
 x=Path(a.xlsx); db=Path(a.db)
 if not x.exists(): raise SystemExit(f'Reference workbook not found: {x}')
 db.parent.mkdir(parents=True,exist_ok=True)
 with sqlite3.connect(db) as con:
  con.execute("""CREATE TABLE IF NOT EXISTS imported_jobs (job_key TEXT PRIMARY KEY, job_title TEXT, company TEXT, education_requirement TEXT, rule_type TEXT, required_levels TEXT, required_subject_families TEXT, review_status TEXT DEFAULT 'PENDING_REVIEW', source_file TEXT, imported_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
  con.execute("""CREATE TABLE IF NOT EXISTS rule_history (id INTEGER PRIMARY KEY AUTOINCREMENT, table_name TEXT, record_key TEXT, action TEXT, changed_at TEXT DEFAULT CURRENT_TIMESTAMP, notes TEXT)""")
  for sheet,table in TABLES.items():
   try: frame=pd.read_excel(x,sheet_name=sheet).fillna('')
   except ValueError: continue
   frame.to_sql(table,con,if_exists='replace',index=False)
  con.commit()
 print(f'Education reference database updated: {db}')
if __name__=='__main__': main()
