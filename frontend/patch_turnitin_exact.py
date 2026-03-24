import re

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'r') as f:
    text = f.read()

new_results = """              <div className="bg-[#f2f2f2] fade-in relative mt-4 print:bg-white print:m-0 print:p-0">
                
                {/* INTERACTIVE CONTROLS (Hidden in print) */}
                <div className="bg-slate-900 p-4 flex justify-between items-center rounded-t-xl print:hidden">
                    <div className="text-white font-bold ml-4 flex items-center gap-2"><SettingsIcon className="w-5 h-5"/> Document Viewer & Summary</div>
                    <div className="flex gap-3">
                      <button onClick={() => window.print()} className="text-sm font-bold text-slate-800 bg-white shadow-sm px-4 py-2 rounded flex items-center gap-2"><Printer className="w-4 h-4" /> Print PDF</button>
                      <button onClick={() => { setResult(null); setFile(null); setRawText(''); }} className="text-sm font-bold text-white bg-slate-700 hover:bg-rose-600 px-4 py-2 rounded flex items-center gap-2"><XCircle className="w-4 h-4" /> Close Report</button>
                    </div>
                </div>

                {/* TURNITIN EXACT RENDER WRAPPER */}
                <div className="font-sans text-black max-w-[850px] mx-auto bg-white shadow-[0_4px_20px_rgba(0,0,0,0.1)] print:shadow-none print:max-w-none">
                  
                  {/* DOCUMENT VIEW */}
                  <div className="p-12 md:p-16 min-h-[1056px] text-justify text-[15px] leading-loose relative" style={{ fontFamily: 'Arial, sans-serif' }}>
                      {result.sentences?.map((s, idx) => {
                        let bgColor = 'transparent';
                        let textColor = 'inherit';
                        let badge = null;
                        
                        if (s.is_plagiarized && s.source_id) {
                          const matchItem = result.match_overview?.find(m => m.id === s.source_id);
                          if (matchItem) {
                            bgColor = matchItem.color;
                            textColor = '#000000'; // Turnitin style is typically solid background with black text, or colorized text
                            // A lot of typical Turnitin outputs use colored text:
                            bgColor = 'transparent';
                            textColor = matchItem.color;
                            badge = <sup className="font-bold text-[10px] ml-1 mr-0.5" style={{color: matchItem.color}}>{s.source_id}</sup>;
                          }
                        } else if (s.is_ai) {
                          bgColor = `rgba(239, 68, 68, 0.15)`; 
                          badge = <sup className="font-black text-[10px] bg-rose-500 text-white px-1 ml-1 rounded-sm shadow-sm relative -top-1 mr-1">AI</sup>;
                        }

                        return (
                          <span key={idx} style={{ backgroundColor: bgColor, color: textColor }} className={(s.is_plagiarized || s.is_ai) ? "inline" : ""}>
                            {badge}{s.text}{' '}
                          </span>
                        );
                      })}
                  </div>

                  {/* SUMMARY REPORT (Turnitin breaks this to a new page) */}
                  <div className="p-12 md:p-16 print:break-before-page border-t border-slate-200 print:border-none" style={{ fontFamily: 'Arial, sans-serif' }}>
                      <h2 className="text-3xl tracking-tight mb-8" style={{ fontWeight: 'normal' }}>ORIGINALITY REPORT</h2>
                      
                      <div className="flex flex-wrap items-end gap-x-12 gap-y-6 mb-12 border-b border-gray-300 pb-8">
                        <div>
                          <div className="text-5xl font-bold" style={{ fontWeight: 'normal', color: 'black' }}>
                            {result.plagiarismScore}%
                          </div>
                          <div className="text-[11px] mt-2 tracking-widest text-gray-500">SIMILARITY INDEX</div>
                        </div>
                        <div>
                          <div className="text-3xl font-bold" style={{ fontWeight: 'normal', color: 'black' }}>
                            {result.turnitin_scores?.internet || 0}%
                          </div>
                          <div className="text-[11px] mt-2 tracking-widest text-gray-500">INTERNET SOURCES</div>
                        </div>
                        <div>
                          <div className="text-3xl font-bold" style={{ fontWeight: 'normal', color: 'black' }}>
                            {result.turnitin_scores?.publications || 0}%
                          </div>
                          <div className="text-[11px] mt-2 tracking-widest text-gray-500">PUBLICATIONS</div>
                        </div>
                        <div>
                          <div className="text-3xl font-bold" style={{ fontWeight: 'normal', color: 'black' }}>
                            {result.turnitin_scores?.student_papers || 0}%
                          </div>
                          <div className="text-[11px] mt-2 tracking-widest text-gray-500">STUDENT PAPERS</div>
                        </div>
                      </div>

                      <h3 className="text-sm font-bold mb-6 tracking-widest text-gray-800">PRIMARY SOURCES</h3>
                      
                      <div className="space-y-6 mb-12">
                        {(!result.match_overview || result.match_overview.length === 0) ? (
                          <div className="text-gray-500 text-sm">No primary sources matching criteria.</div>
                        ) : (
                          result.match_overview.map((m, idx) => (
                            <div key={idx} className="flex gap-4">
                              <div className="text-sm font-bold w-6 text-right" style={{ color: m.color }}>
                                {m.id}
                              </div>
                              <div className="flex-1">
                                <div className="text-[15px] font-bold text-gray-900 underline text-blue-800" style={{ textDecorationColor: m.color, color: m.color }}>
                                  {m.source}
                                </div>
                                <div className="text-sm text-gray-500 italic mt-0.5">
                                  {m.type}
                                </div>
                              </div>
                              <div className="text-sm font-bold w-12 text-right">
                                {m.percentage}%
                              </div>
                            </div>
                          ))
                        )}
                      </div>

                      {/* EXCLUDE SETTINGS RECORD */}
                      <div className="text-xs text-gray-500 space-y-1 mt-12 pt-8 border-t border-gray-300">
                          <div className="flex gap-2"><span>Exclude quotes</span> <span>{excludeQuotes ? 'On' : 'Off'}</span></div>
                          <div className="flex gap-2"><span>Exclude bibliography</span> <span>{excludeBiblio ? 'On' : 'Off'}</span></div>
                          <div className="flex gap-2"><span>Exclude matches</span> <span>{excludeSmallMatches ? '< 8 words' : 'Off'}</span></div>
                      </div>
                  </div>

                </div>
              </div>"""

# Replace the specific UI segment with the exact Turnitin copy
orig_block = re.search(r'(?s)<div className="bg-white rounded-3xl shadow-sm border border-slate-200 overflow-hidden fade-in relative mt-4 print:shadow-none print:border-none print:mt-0 pb-16">.*?</div>\s*\</div>\s*\)\}', text)
if orig_block:
    text = text.replace(orig_block.group(0), new_results + '\n            )}')

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'w') as f:
    f.write(text)

