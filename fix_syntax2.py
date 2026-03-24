import re

with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

# Try to find the buggy split logic
import re
text = re.sub(r"paragraphs\s*=\s*\[Paragraph\(p,\s*styles\['Normal'\]\)\s*for\s*p\s*in\s*text_content\.split\('[\s\n]*'\)\s*if\s*p\.strip\(\)\]", 
              "paragraphs = [Paragraph(p, styles['Normal']) for p in text_content.split('\\n') if p.strip()]", text)

with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'w') as f:
    f.write(text)

