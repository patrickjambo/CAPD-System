import re

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'r') as f:
    text = f.read()

text = text.replace('Bearer ${token}', 'Bearer ${localStorage.getItem(\'token\')}')
text = text.replace("import { Upload, FileText, AlertTriangle, Shield, Search, Activity, Database, Image as ImageIcon, Printer, XCircle, LogOut, Settings as SettingsIcon, Users, Download }", "import { Upload, FileText, AlertTriangle, Shield, Search, Activity, Database, Image as ImageIcon, XCircle, LogOut, Settings as SettingsIcon, Users, Download }")

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'w') as f:
    f.write(text)

