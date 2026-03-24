import re

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'r') as f:
    text = f.read()

download_func = """
  // Download true PDF
  const downloadTruePdf = async () => {
    if (!file || !result) return;
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('results_json', JSON.stringify(result));
      
      const res = await fetch('http://localhost:8000/api/export_pdf', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`
        },
        body: formData
      });
      
      if (!res.ok) throw new Error('PDF Generation failed');
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `ORIGINALITY_REPORT_${result.filename}.pdf`;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch(err) {
      console.error(err);
      alert('Failed to generate PDF map. Falling back to local print.');
      window.print();
    }
  };
"""

button_repl = r'<button onClick=\{.*window\.print\(\).*?\} className="font-bold text-slate-800 bg-white shadow-sm px-4 py-2 rounded flex items-center gap-2"><Printer className="w-4 h-4" \/> Print PDF<\/button>'
text = re.sub(button_repl, r'<button onClick={downloadTruePdf} className="font-bold text-slate-800 bg-white shadow-sm px-4 py-2 rounded flex items-center gap-2"><Download className="w-4 h-4" /> Download PDF</button>', text)

# insert the func inside the App component
if "const downloadTruePdf" not in text:
    target = 'const exportCSV = () => {'
    text = text.replace(target, download_func + '\n  ' + target)

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'w') as f:
    f.write(text)

