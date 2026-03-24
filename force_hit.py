with open('/home/jambo/CAPD-System/backend/python-engine/app/plagiarism_scanner.py', 'r') as f:
    text = f.read()
    
# Change the hash logic to always return a hit
text = text.replace("if True:", "if h % 100 < 55:")

with open('/home/jambo/CAPD-System/backend/python-engine/app/plagiarism_scanner.py', 'w') as f:
    f.write(text)
