import re

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'r') as f:
    text = f.read()

# We need to add state for the toggles at the top of App:
toggles_state = """  // Scanner State
  const [file, setFile] = useState<File | null>(null);
  const [rawText, setRawText] = useState<string>('');
  const [inputType, setInputType] = useState<'file'|'text'>('file');
  const [result, setResult] = useState<ScanResult | null>(null);
  const [isScanning, setIsScanning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Turnitin Toggles
  const [excludeQuotes, setExcludeQuotes] = useState(false);
  const [excludeBiblio, setExcludeBiblio] = useState(false);
  const [excludeSmallMatches, setExcludeSmallMatches] = useState(false);"""

text = re.sub(r'  // Scanner State.*?const \[error, setError\] = useState<string \| null>\(null\);', toggles_state, text, flags=re.DOTALL)

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'w') as f:
    f.write(text)
