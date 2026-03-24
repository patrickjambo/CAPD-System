import re

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'r') as f:
    text = f.read()

text = text.replace("result.turnitin_scores?.internet <", "(result.turnitin_scores?.internet ?? 0) <")
text = text.replace("result.turnitin_scores?.publications <", "(result.turnitin_scores?.publications ?? 0) <")
text = text.replace("result.turnitin_scores?.student_papers <", "(result.turnitin_scores?.student_papers ?? 0) <")

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'w') as f:
    f.write(text)

