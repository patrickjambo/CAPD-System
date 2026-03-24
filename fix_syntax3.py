with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'r') as f:
    lines = f.readlines()

new_lines = []
skip = False
for i, line in enumerate(lines):
    if "paragraphs = [Paragraph(p, styles['Normal']) for p in text_content.split('" in line:
        new_lines.append("            paragraphs = [Paragraph(p, styles['Normal']) for p in text_content.split('\\n') if p.strip()]\n")
        skip = True
    elif skip:
        if "') if p.strip()]" in line:
            skip = False # we skipped the broken part
    else:
        new_lines.append(line)

with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'w') as f:
    f.writelines(new_lines)
