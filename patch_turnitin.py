import re

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'r') as f:
    text = f.read()

# I want to change:
# textColor = matchItem.color;
# to:
# textColor = 'inherit';
    
text = text.replace("textColor = matchItem.color;", "textColor = 'inherit'; // Turnitin leaves text color black for readability")

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'w') as f:
    f.write(text)

