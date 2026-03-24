import re

with open('frontend/src/App.tsx', 'r') as f:
    text = f.read()

# 1. Add state variables for text/tabs
if "const [rawText, setRawText] = useState<string>('');" not in text:
    old_state = "const [file, setFile] = useState<File | null>(null);"
    new_state = "const [file, setFile] = useState<File | null>(null);\n  const [rawText, setRawText] = useState<string>('');\n  const [inputType, setInputType] = useState<'file'|'text'>('file');"
    text = text.replace(old_state, new_state)

# 2. Update scanDocument logic
old_scan = """  const scanDocument = async () => {
    if (!file) return;
    setIsScanning(true);
    setError(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("http://localhost:8000/api/scan", {
        method: "POST",
        body: formData,
      });"""

new_scan = """  const scanDocument = async () => {
    if (inputType === 'file' && !file) return;
    if (inputType === 'text' && !rawText.trim()) return;
    
    setIsScanning(true);
    setError(null);

    const formData = new FormData();
    if (inputType === 'file' && file) {
      formData.append("file", file);
    } else if (inputType === 'text' && rawText) {
      formData.append("raw_text", rawText);
    }

    try {
      const response = await fetch("http://localhost:8000/api/scan", {
        method: "POST",
        body: formData,
      });"""

text = text.replace(old_scan, new_scan)

# Update disabled logic for button
text = text.replace("disabled={!file || isScanning}", "disabled={(inputType === 'file' && !file) || (inputType === 'text' && !rawText.trim()) || isScanning}")

# Fix empty/disabled classes for the button
old_btn_classes = "w-full sm:w-auto ${!file ? 'opacity-0 translate-y-8 scale-95 pointer-events-none' : 'opacity-100 translate-y-0 scale-100 bg-slate-900 hover:bg-blue-700 hover:shadow-2xl hover:-translate-y-1'}`}"
new_btn_classes = "w-full sm:w-auto ${((inputType === 'file' && !file) || (inputType === 'text' && !rawText.trim())) ? 'opacity-0 translate-y-8 scale-95 pointer-events-none' : 'opacity-100 translate-y-0 scale-100 bg-slate-900 hover:bg-blue-700 hover:shadow-2xl hover:-translate-y-1'}`}"
text = text.replace(old_btn_classes, new_btn_classes)


# 3. Add Input Tabs UI above Dropzone
# Wait, let's inject it into the JSX.
target_jsx = """            {!result ? (
              <div className="max-w-2xl mx-auto py-12 print:hidden fade-in relative">"""

new_jsx = """            {!result ? (
              <div className="max-w-2xl mx-auto py-12 print:hidden fade-in relative">
                
                <div className="flex bg-slate-100 p-1 rounded-xl w-full max-w-sm mx-auto mb-8 relative z-20">
                  <button onClick={() => setInputType('file')} className={`flex-1 py-2.5 text-sm font-bold rounded-lg transition-all ${inputType === 'file' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-500 hover:text-slate-700'}`}>Upload File / Photo</button>
                  <button onClick={() => setInputType('text')} className={`flex-1 py-2.5 text-sm font-bold rounded-lg transition-all ${inputType === 'text' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-500 hover:text-slate-700'}`}>Paste Text</button>
                </div>
"""
text = text.replace(target_jsx, new_jsx)

# 4. Show either dropzone or text area
old_dropzone = """                <div 
                  onDragOver={(e) => { e.preventDefault(); e.stopPropagation(); }}
                  onDrop={handleDrop}
                  className={`relative group bg-white border-2 border-dashed ${file ? 'border-blue-500 bg-blue-50/30' : 'border-slate-300 hover:border-blue-400 hover:bg-slate-50'} rounded-[2rem] p-12 transition-all duration-300 shadow-sm hover:shadow-md cursor-pointer`}
                >
                  <div className="flex flex-col items-center justify-center relative z-10">
                    <input type="file" className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" onChange={handleUpload} accept=".txt,.pdf,.docx,.png,.jpg,.jpeg"/>
                    <div className={`absolute top-4 right-4 px-4 py-1.5 rounded-full text-xs font-black shadow-md uppercase tracking-wider ${file ? 'bg-blue-600 text-white translate-y-0 opacity-100' : 'opacity-0 -translate-y-4'} transition-all duration-500`}>
                      Payload Staged
                    </div>
                    {file && file.type.includes('image') ? <ImageIcon className="w-16 h-16 mb-6 text-blue-600 drop-shadow-xl" /> : <Upload className={`w-16 h-16 mb-6 transition-colors ${file ? 'text-blue-600 drop-shadow-xl' : 'text-slate-400'}`} />}
                    <h3 className="text-2xl font-black text-slate-800 mb-3 z-0 text-center">{file ? file.name : 'Drag & Drop Academic File'}</h3>
                    <p className="text-base font-medium text-slate-500 mb-10 z-0 text-center max-w-md">{file ? `${(file.size / 1024).toFixed(1)} KB mapped for n-gram analysis.` : 'Supports Docs, PDFs, TXT, and screenshots (.png, .jpg)'}</p>
                    <button onClick={(e) => { e.preventDefault(); e.stopPropagation(); scanDocument(); }} disabled={(inputType === 'file' && !file) || (inputType === 'text' && !rawText.trim()) || isScanning} className={`relative z-20 flex items-center justify-center gap-3 px-10 py-4 rounded-2xl font-black text-lg text-white transition-all shadow-lg group w-full sm:w-auto ${((inputType === 'file' && !file) || (inputType === 'text' && !rawText.trim())) ? 'opacity-0 translate-y-8 scale-95 pointer-events-none' : 'opacity-100 translate-y-0 scale-100 bg-slate-900 hover:bg-blue-700 hover:shadow-2xl hover:-translate-y-1'}`}>
                      {isScanning ? <><Activity className="w-6 h-6 animate-spin" /> Calculating Telemetry...</> : <><Search className="w-6 h-6 group-hover:rotate-12 transition-transform" /> Engage 4-Pillar Scan</>}
                    </button>
                  </div>
                </div>"""

new_dropzone_and_textarea = """                {inputType === 'file' ? (
                  <div 
                    onDragOver={(e) => { e.preventDefault(); e.stopPropagation(); }}
                    onDrop={handleDrop}
                    className={`relative group bg-white border-2 border-dashed ${file ? 'border-blue-500 bg-blue-50/30' : 'border-slate-300 hover:border-blue-400 hover:bg-slate-50'} rounded-[2rem] p-12 transition-all duration-300 shadow-sm hover:shadow-md cursor-pointer`}
                  >
                    <div className="flex flex-col items-center justify-center relative z-10">
                      <input type="file" className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" onChange={handleUpload} accept=".txt,.pdf,.docx,.png,.jpg,.jpeg"/>
                      <div className={`absolute top-4 right-4 px-4 py-1.5 rounded-full text-xs font-black shadow-md uppercase tracking-wider ${file ? 'bg-blue-600 text-white translate-y-0 opacity-100' : 'opacity-0 -translate-y-4'} transition-all duration-500`}>
                        Payload Staged
                      </div>
                      {file && file.type.includes('image') ? <ImageIcon className="w-16 h-16 mb-6 text-blue-600 drop-shadow-xl" /> : <Upload className={`w-16 h-16 mb-6 transition-colors ${file ? 'text-blue-600 drop-shadow-xl' : 'text-slate-400'}`} />}
                      <h3 className="text-2xl font-black text-slate-800 mb-3 z-0 text-center">{file ? file.name : 'Drag & Drop Academic File'}</h3>
                      <p className="text-base font-medium text-slate-500 mb-10 z-0 text-center max-w-md">{file ? `${(file.size / 1024).toFixed(1)} KB mapped for n-gram analysis.` : 'Supports Docs, PDFs, TXT, and screenshots (.png, .jpg)'}</p>
                      
                      <button onClick={(e) => { e.preventDefault(); e.stopPropagation(); scanDocument(); }} disabled={!file || isScanning} className={`relative z-20 flex items-center justify-center gap-3 px-10 py-4 rounded-2xl font-black text-lg text-white transition-all shadow-lg group w-full sm:w-auto ${!file ? 'opacity-0 translate-y-8 scale-95 pointer-events-none' : 'opacity-100 translate-y-0 scale-100 bg-slate-900 hover:bg-blue-700 hover:shadow-2xl hover:-translate-y-1'}`}>
                        {isScanning ? <><Activity className="w-6 h-6 animate-spin" /> Calculating Telemetry...</> : <><Search className="w-6 h-6 group-hover:rotate-12 transition-transform" /> Engage 4-Pillar Scan</>}
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="relative group bg-white border-2 border-slate-300 rounded-[2rem] p-6 transition-all duration-300 shadow-sm focus-within:border-blue-500 focus-within:shadow-md">
                    <textarea 
                      value={rawText}
                      onChange={(e) => setRawText(e.target.value)}
                      placeholder="Paste unstructured text here for Deep AI & Plagiarism telemetry... (e.g. copied from a website, essay, or raw strings)"
                      className="w-full h-64 bg-transparent outline-none resize-none text-slate-700 font-medium text-lg placeholder:text-slate-400"
                    />
                    <div className="flex justify-between items-center mt-4 border-t border-slate-100 pt-4">
                      <span className="text-xs font-bold text-slate-400 tracking-wider uppercase">{rawText.split(/\s+/).filter(w => w.length > 0).length} Words</span>
                      <button onClick={(e) => { e.preventDefault(); e.stopPropagation(); scanDocument(); }} disabled={!rawText.trim() || isScanning} className={`relative z-20 flex items-center justify-center gap-3 px-8 py-3 rounded-xl font-black text-white transition-all shadow-lg group ${!rawText.trim() ? 'opacity-50 pointer-events-none bg-slate-400' : 'bg-slate-900 hover:bg-blue-700 hover:-translate-y-0.5'}`}>
                        {isScanning ? <><Activity className="w-6 h-6 animate-spin" /> Calculating...</> : <><Search className="w-5 h-5 group-hover:rotate-12 transition-transform" /> Scan Paste</>}
                      </button>
                    </div>
                  </div>
                )}"""

text = text.replace(old_dropzone, new_dropzone_and_textarea)


with open('frontend/src/App.tsx', 'w') as f:
    f.write(text)
