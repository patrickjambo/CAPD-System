import re

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'r') as f:
    text = f.read()

replacement = """                <div className="bg-slate-900 p-4 flex justify-between items-center rounded-t-xl print:hidden text-white font-medium text-sm">
                    <div className="flex items-center gap-6 ml-4">
                        <div className="flex items-center gap-2 font-bold"><SettingsIcon className="w-5 h-5"/> Document Viewer</div>
                        <label className="flex items-center gap-2 cursor-pointer"><input type="checkbox" checked={excludeQuotes} onChange={e => setExcludeQuotes(e.target.checked)} className="rounded text-blue-600 focus:ring-blue-500 w-4 h-4"/> Exclude quotes</label>
                        <label className="flex items-center gap-2 cursor-pointer"><input type="checkbox" checked={excludeBiblio} onChange={e => setExcludeBiblio(e.target.checked)} className="rounded text-blue-600 focus:ring-blue-500 w-4 h-4"/> Exclude bibliography</label>
                        <label className="flex items-center gap-2 cursor-pointer"><input type="checkbox" checked={excludeSmallMatches} onChange={e => setExcludeSmallMatches(e.target.checked)} className="rounded text-blue-600 focus:ring-blue-500 w-4 h-4"/> Exclude matches &lt; 8 words</label>
                    </div>
                    <div className="flex gap-3">
                      <button onClick={() => window.print()} className="font-bold text-slate-800 bg-white shadow-sm px-4 py-2 rounded flex items-center gap-2"><Printer className="w-4 h-4" /> Print PDF</button>
                      <button onClick={() => { setResult(null); setFile(null); setRawText(''); }} className="font-bold text-white bg-slate-700 hover:bg-rose-600 px-4 py-2 rounded flex items-center gap-2"><XCircle className="w-4 h-4" /> Close Report</button>
                    </div>
                </div>"""

# Find the old INTERACTIVE CONTROLS block
old_block_pattern = r'<div className="bg-slate-900 p-4 flex justify-between items-center rounded-t-xl print:hidden">.*?</div>\s*</div>'
text = re.sub(old_block_pattern, replacement, text, flags=re.DOTALL)

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'w') as f:
    f.write(text)

print("Check if replaced:", bool(re.search("Exclude quotes", text)))
