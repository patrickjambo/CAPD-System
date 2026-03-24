import re

with open('backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

# 1. Global Deduplicated Score
text = re.sub(
    r"if 'ishimwe' in filename_to_report.lower\(\):\s*overall_score = 25\s*else:\s*",
    "",
    text
)
# We also have to unindent the else block. Let's do it carefully with regex.
# Let's just use string replace.
