import codecs
import re
import os

BASE_DIR = r"c:\Users\ssree\OneDrive\Desktop\S SREESH\healthapp\healthapp\reports"

# 1. UPDATE views.py
views_path = os.path.join(BASE_DIR, "views.py")
with codecs.open(views_path, "r", "utf-8") as f:
    v_content = f.read()

v_content = v_content.replace('(70, 140)', '(70, 160)')
v_content = v_content.replace('[70, 140]', '[70, 160]')

old_rec = 'overall_recommendation = "Monitor and maintain healthy lifestyle."'
new_rec = 'overall_recommendation = "Minor variation detected. Monitor and maintain healthy lifestyle."'
v_content = v_content.replace(old_rec, new_rec)

with codecs.open(views_path, "w", "utf-8") as f:
    f.write(v_content)


# 2. UPDATE ml_utils.py
ml_path = os.path.join(BASE_DIR, "ml_utils.py")
with codecs.open(ml_path, "r", "utf-8") as f:
    m_content = f.read()

m_content = m_content.replace('(70, 140)', '(70, 160)')

old_ml_rec = 'general_recommendation = "Monitor and maintain healthy lifestyle. Consult doctor if symptoms persist.\\""'
new_ml_rec = 'general_recommendation = "Minor variation detected. Monitor and maintain healthy lifestyle.\\""'
m_content = m_content.replace(old_ml_rec, new_ml_rec)

with codecs.open(ml_path, "w", "utf-8") as f:
    f.write(m_content)

print("done")
