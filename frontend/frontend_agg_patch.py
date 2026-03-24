with open("frontend/src/App.tsx", "r") as f:
    content = f.read()

aggregation_ui = """            <div className="flex justify-between items-center mb-6">
              <h2 className="text-4xl font-extrabold text-slate-900">Historical Ledger</h2>
              {/* Point 37: Complex CSV Exporter restricted to Ledger */}
              {reports.length > 0 && (
                <button onClick={exportCSV} className="flex items-center gap-2 bg-white border border-slate-200 text-slate-700 px-4 py-2 rounded-xl font-bold shadow-sm hover:text-blue-600 hover:border-blue-200 transition-all">
                  <Download className="w-4 h-4"/> Extract Dataset
                </button>
              )}
            </div>

            {/* Dash Widgets */}
            {reports.length > 0 && (
              <div className="grid grid-cols-3 gap-6 mb-8">
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
                  <h3 className="text-sm font-black text-slate-500 uppercase tracking-wider mb-2">Total Evaluated</h3>
                  <div className="text-3xl font-black text-slate-800">{reports.length} <span className="text-lg font-medium text-slate-400">docs</span></div>
                </div>
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
                  <h3 className="text-sm font-black text-slate-500 uppercase tracking-wider mb-2">Avg AI Hit</h3>
                  <div className="text-3xl font-black text-blue-600">{(reports.reduce((acc, r) => acc + r.aiScore, 0) / (reports.length || 1)).toFixed(1)}%</div>
                </div>
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
                  <h3 className="text-sm font-black text-slate-500 uppercase tracking-wider mb-2">Flagged Ratio</h3>
                  <div className="text-3xl font-black text-rose-600">{((reports.filter(r => r.status === 'flagged').length / (reports.length || 1)) * 100).toFixed(1)}%</div>
                </div>
              </div>
            )}
"""

# Replace the heading section and add widgets
content = content.replace("""            <div className="flex justify-between items-center mb-6">
              <h2 className="text-4xl font-extrabold text-slate-900">Historical Ledger</h2>
              {/* Point 37: Complex CSV Exporter restricted to Ledger */}
              {reports.length > 0 && (
                <button onClick={exportCSV} className="flex items-center gap-2 bg-white border border-slate-200 text-slate-700 px-4 py-2 rounded-xl font-bold shadow-sm hover:text-blue-600 hover:border-blue-200 transition-all">
                  <Download className="w-4 h-4"/> Extract Dataset
                </button>
              )}
            </div>""", aggregation_ui)

with open("frontend/src/App.tsx", "w") as f:
    f.write(content)
