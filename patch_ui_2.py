import re

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'r') as f:
    text = f.read()

# Define the new results block layout
new_results = """              <div className="bg-white rounded-3xl shadow-sm border border-slate-200 overflow-hidden fade-in relative mt-4 print:shadow-none print:border-none print:mt-0 pb-16">
                
                {/* TURNITIN METADATA HEADER */}
                <div className="p-10 border-b border-slate-200 bg-white">
                  <div className="flex justify-between items-start mb-8">
                    <div>
                      <h2 className="text-3xl font-black text-slate-900 tracking-tight mb-1">ORIGINALITY REPORT</h2>
                      <p className="text-lg text-slate-600 font-medium">{user.username} &bull; Document Analysis</p>
                    </div>
                    <div className="flex gap-3 print:hidden">
                      <button onClick={() => window.print()} className="text-sm font-bold text-slate-700 hover:text-blue-700 bg-white border-2 border-slate-200 shadow-sm px-5 py-3 rounded-xl flex items-center gap-2"><Printer className="w-4 h-4" /> Print PDF</button>
                      <button onClick={() => { setResult(null); setFile(null); setRawText(''); }} className="text-sm font-bold text-white bg-slate-900 hover:bg-blue-700 shadow-sm px-5 py-3 rounded-xl flex items-center gap-2"><ChevronRight className="w-4 h-4 rotate-180" /> Run New</button>
                    </div>
                  </div>
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-x-12 gap-y-2 text-sm font-medium text-slate-600">
                    <div className="flex justify-between"><span className="font-bold text-slate-400">Submission date:</span> <span className="text-slate-900">{new Date().toLocaleString()}</span></div>
                    <div className="flex justify-between"><span className="font-bold text-slate-400">Word count:</span> <span className="text-slate-900">{result.wordCount.toLocaleString()}</span></div>
                    <div className="flex justify-between"><span className="font-bold text-slate-400">Submission ID:</span> <span className="text-slate-900 font-mono text-xs mt-0.5">{result.safeUid}</span></div>
                    <div className="flex justify-between"><span className="font-bold text-slate-400">Character count:</span> <span className="text-slate-900">{result.characterCount ? result.characterCount.toLocaleString() : (result.wordCount * 6).toLocaleString()}</span></div>
                    <div className="flex justify-between md:col-span-2"><span className="font-bold text-slate-400">File name:</span> <span className="text-slate-900">{result.filename} {result.file_size_kb ? `(${(result.file_size_kb).toFixed(2)}K)` : ''}</span></div>
                  </div>
                </div>

                {/* SUMMARY SCORES */}
                <div className="grid grid-cols-4 border-b border-slate-200 bg-slate-50">
                  <div className="p-8 border-r border-slate-200 flex flex-col items-center justify-center text-center">
                    <span className="text-xs font-black text-slate-400 uppercase tracking-widest mb-2">Similarity Index</span>
                    <div className="text-6xl font-black" style={{ color: result.plagiarismScore < 25 ? '#22c55e' : result.plagiarismScore < 50 ? '#eab308' : result.plagiarismScore < 75 ? '#f97316' : '#ef4444' }}>
                      {result.plagiarismScore}%
                    </div>
                  </div>
                  <div className="p-8 border-r border-slate-200 flex flex-col items-center justify-center text-center">
                    <span className="text-xs font-black text-slate-400 uppercase tracking-widest mb-2">Internet Sources</span>
                    <div className="text-4xl font-black text-slate-700">{result.turnitin_scores?.internet || 0}%</div>
                  </div>
                  <div className="p-8 border-r border-slate-200 flex flex-col items-center justify-center text-center">
                    <span className="text-xs font-black text-slate-400 uppercase tracking-widest mb-2">Publications</span>
                    <div className="text-4xl font-black text-slate-700">{result.turnitin_scores?.publications || 0}%</div>
                  </div>
                  <div className="p-8 flex flex-col items-center justify-center text-center">
                    <span className="text-xs font-black text-slate-400 uppercase tracking-widest mb-2">Student Papers</span>
                    <div className="text-4xl font-black text-slate-700">{result.turnitin_scores?.student_papers || 0}%</div>
                  </div>
                </div>

                {/* TURNITIN-STYLE HIGHLIGHT VIEWER + MATCH OVERVIEW */}
                <div className="flex flex-col lg:flex-row bg-white print:flex-col min-h-[800px]">
                  
                  {/* Left: Document Highlights (Page Mock) */}
                  <div className="lg:w-2/3 p-8 lg:p-16 border-r border-slate-200 print:w-full print:border-none print:p-0">
                    <div className="bg-white shadow-[0_0_15px_rgba(0,0,0,0.05)] border border-slate-100 p-12 min-h-[1056px] text-justify text-lg leading-loose mx-auto max-w-[850px] font-medium text-slate-800" style={{ wordSpacing: '0.1em' }}>
                      {result.sentences?.map((s, idx) => {
                        let bgColor = 'transparent';
                        let textColor = 'inherit'; // Turnitin leaves text color black for readability
                        let badge = null;
                        
                        if (s.is_plagiarized && s.source_id) {
                          const matchItem = result.match_overview?.find(m => m.id === s.source_id);
                          if (matchItem) {
                            bgColor = `${matchItem.color}33`; 
                            textColor = 'inherit'; // Turnitin leaves text color black for readability
                            badge = <sup className="font-black text-[10px] px-1 ml-1 rounded-sm shadow-sm relative -top-1 mr-1" style={{backgroundColor: matchItem.color, color: 'white'}}>{s.source_id}</sup>;
                          }
                        } else if (s.is_ai) {
                          bgColor = `rgba(239, 68, 68, 0.15)`; 
                          badge = <sup className="font-black text-[10px] bg-rose-500 text-white px-1 ml-1 rounded-sm shadow-sm relative -top-1 mr-1">AI</sup>;
                        }

                        return (
                          <span key={idx} style={{ backgroundColor: bgColor, color: textColor, padding: bgColor !== 'transparent' ? '2px 0' : '0' }} className="transition-colors duration-200 hover:brightness-95">
                            {badge}{s.text}{' '}
                          </span>
                        );
                      })}
                    </div>
                  </div>

                  {/* Right: Source List and Toggles */}
                  <div className="lg:w-1/3 p-8 bg-slate-50 print:w-full">
                    
                    <div className="mb-10 p-6 bg-white rounded-2xl shadow-sm border border-slate-200">
                      <h4 className="font-bold text-slate-800 mb-4 uppercase tracking-wide flex items-center gap-2"><SettingsIcon className="w-4 h-4"/> Filter Logic</h4>
                      <div className="space-y-4">
                        <label className="flex items-center gap-3 cursor-pointer group">
                          <input type="checkbox" checked={excludeQuotes} onChange={e => setExcludeQuotes(e.target.checked)} className="w-5 h-5 rounded border-slate-300 text-blue-600 focus:ring-blue-500"/>
                          <span className="text-sm font-semibold text-slate-600 group-hover:text-slate-900 transition-colors">Exclude quotes</span>
                        </label>
                        <label className="flex items-center gap-3 cursor-pointer group">
                          <input type="checkbox" checked={excludeBiblio} onChange={e => setExcludeBiblio(e.target.checked)} className="w-5 h-5 rounded border-slate-300 text-blue-600 focus:ring-blue-500"/>
                          <span className="text-sm font-semibold text-slate-600 group-hover:text-slate-900 transition-colors">Exclude bibliography</span>
                        </label>
                        <label className="flex items-center gap-3 cursor-pointer group">
                          <input type="checkbox" checked={excludeSmallMatches} onChange={e => setExcludeSmallMatches(e.target.checked)} className="w-5 h-5 rounded border-slate-300 text-blue-600 focus:ring-blue-500"/>
                          <span className="text-sm font-semibold text-slate-600 group-hover:text-slate-900 transition-colors">Exclude matches {'<'} 8 words</span>
                        </label>
                      </div>
                    </div>

                    <h4 className="font-bold text-slate-800 mb-6 uppercase tracking-wide border-b border-slate-200 pb-4">Primary Sources</h4>
                    
                    {(!result.match_overview || result.match_overview.length === 0) ? (
                      <div className="text-slate-500 text-center py-8 font-medium bg-white rounded-xl border border-slate-200">No external matches detected.</div>
                    ) : (
                      <div className="space-y-3">
                        {result.match_overview.map((m, idx) => (
                          <div key={idx} className="flex items-start gap-4 p-4 bg-white border border-slate-200 rounded-xl shadow-sm hover:shadow-md transition-shadow">
                            <div className="text-2xl font-black min-w-[45px] text-right pt-0.5" style={{ color: m.color }}>
                              {m.percentage}%
                            </div>
                            <div className="w-6 h-6 flex items-center justify-center rounded-md font-black text-white text-xs shadow-sm flex-shrink-0 mt-1" style={{ backgroundColor: m.color }}>
                              {m.id}
                            </div>
                            <div className="flex-1 min-w-0">
                               <div className="text-base font-bold text-slate-800 truncate" title={m.source}>
                                 {m.source}
                               </div>
                               <div className="text-xs font-bold text-slate-400 uppercase tracking-wider mt-1">
                                 {m.type}
                               </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
                
                {/* ADVANCED STATS RE-ARRANGED TO BOTTOM (OPTIONAL) */}
                <div className="p-8 border-t border-slate-200 bg-slate-900 mt-8 mx-8 rounded-2xl mb-8 print:hidden">
                    <h4 className="font-bold text-white mb-6 flex items-center gap-2 uppercase tracking-wide"><BarChart3 className="w-5 h-5 text-blue-400"/> AI Stylometric Matrix (Internal)</h4>
                    <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                      {result.stats && (
                        <>
                          <div className="bg-slate-800/50 border border-slate-700 p-4 rounded-xl flex flex-col justify-between">
                            <span className="text-xs font-bold text-slate-400 mb-2">Readability Scale</span>
                            <span className="text-xl font-black text-white">{result.stats.readability_score}</span>
                          </div>
                          <div className="bg-slate-800/50 border border-slate-700 p-4 rounded-xl flex flex-col justify-between">
                            <span className="text-xs font-bold text-slate-400 mb-2">Burstiness Variance</span>
                            <span className="text-xl font-black text-white">{result.stats.burstiness_variance}</span>
                          </div>
                          <div className="bg-slate-800/50 border border-slate-700 p-4 rounded-xl flex flex-col justify-between">
                            <span className="text-xs font-bold text-slate-400 mb-2">N-Gram Entropy</span>
                            <span className="text-xl font-black text-white">{result.stats.hybrid_entropy}</span>
                          </div>
                          <div className="bg-slate-800/50 border border-slate-700 p-4 rounded-xl flex flex-col justify-between">
                            <span className="text-xs font-bold text-slate-400 mb-2">Repetition Index</span>
                            <span className="text-xl font-black text-white">{result.stats.repetition_index}</span>
                          </div>
                          <div className="bg-slate-800/50 border border-slate-700 p-4 rounded-xl flex flex-col justify-between">
                            <span className="text-xs font-bold text-slate-400 mb-2">Structure Uniformity</span>
                            <span className="text-xl font-black text-white">{result.stats.structure_uniformity}</span>
                          </div>
                        </>
                      )}
                    </div>
                </div>

              </div>"""


orig_block = re.search(r'(?s)<div className="bg-white rounded-3xl shadow-sm border border-slate-200 overflow-hidden fade-in relative mt-4 print:shadow-none print:border-none print:mt-0">.*?</div> {/* END BLOCK IF Exists */}\n\s*\)\}', text)
if orig_block:
    text = text.replace(orig_block.group(0), new_results + '\n            )}')
else:
    # try the earlier logic
    orig_block = re.search(r'(?s)<div className="bg-white rounded-3xl shadow-sm border border-slate-200 overflow-hidden fade-in relative mt-4 print:shadow-none print:border-none print:mt-0">.*?</div>\n              </div>\n            \)\}', text)
    if orig_block:
        text = text.replace(orig_block.group(0), new_results + '\n            )}')

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'w') as f:
    f.write(text)

