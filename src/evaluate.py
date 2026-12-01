import pandas as pd,joblib
from sklearn.metrics import classification_report,confusion_matrix
d=pd.read_csv('data/processed/labeled_cv_job_pairs.csv').dropna(subset=['text','label']);m=joblib.load('models/matching_model.joblib');p=m.predict(d.text.astype(str));print(classification_report(d.label.astype(int),p,zero_division=0));print(confusion_matrix(d.label.astype(int),p))
