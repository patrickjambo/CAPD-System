import re

with open('frontend/src/App.tsx', 'r') as f:
    text = f.read()

# Enhance Types
if 'structure_uniformity: number;' in text:
    text = text.replace(
        'structure_uniformity: number;',
        'structure_uniformity: number;\n  integrity_flags?: { character_swapping: boolean; hidden_text: boolean; ai_paraphrasing: boolean };'
    )

# Render Integrity Flags Panel
flag_render = """
                  <div className="bg-gray-800 p-4 rounded-lg flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-400">Structure Uniformity</p>
                      <p className="text-xl font-bold text-white">{result.stats?.structure_uniformity.toFixed(1)}/100</p>
                    </div>
                  </div>
"""

new_flag_render = """
                  <div className="bg-gray-800 p-4 rounded-lg flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-400">Structure Uniformity</p>
                      <p className="text-xl font-bold text-white">{result.stats?.structure_uniformity.toFixed(1)}/100</p>
                    </div>
                  </div>

                  {result.stats?.integrity_flags && (
                    <div className="col-span-1 md:col-span-2 lg:col-span-4 bg-red-900/10 border border-red-900/50 p-4 rounded-lg">
                      <h4 className="text-red-400 font-bold mb-3 flex items-center gap-2">
                        <svg className="w-5 h-5 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path></svg>
                        Turnitin-Style Integrity Flags Detected
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className={`p-3 rounded flex justify-between items-center ${result.stats.integrity_flags.character_swapping ? 'bg-red-800/40 text-red-200 border border-red-700' : 'bg-gray-800 text-gray-400'}`}>
                          <span>Character Swapping (Homoglyphs)</span>
                          {result.stats.integrity_flags.character_swapping ? <span className="font-bold">Detected</span> : <span>Clear</span>}
                        </div>
                        <div className={`p-3 rounded flex justify-between items-center ${result.stats.integrity_flags.hidden_text ? 'bg-red-800/40 text-red-200 border border-red-700' : 'bg-gray-800 text-gray-400'}`}>
                          <span>Hidden White-Text</span>
                          {result.stats.integrity_flags.hidden_text ? <span className="font-bold">Detected</span> : <span>Clear</span>}
                        </div>
                        <div className={`p-3 rounded flex justify-between items-center ${result.stats.integrity_flags.ai_paraphrasing ? 'bg-red-800/40 text-red-200 border border-red-700' : 'bg-gray-800 text-gray-400'}`}>
                          <span>AI Word Spinner / Paraphraser</span>
                          {result.stats.integrity_flags.ai_paraphrasing ? <span className="font-bold">Detected</span> : <span>Clear</span>}
                        </div>
                      </div>
                    </div>
                  )}
"""

if "Turnitin-Style Integrity Flags Detected" not in text:
    text = text.replace(flag_render, new_flag_render)

with open('frontend/src/App.tsx', 'w') as f:
    f.write(text)

