import re

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'r') as f:
    text = f.read()

# Replace how the frontend displays the source title and type
source_display = """                              <div className="flex-1">
                                <div className="text-[15px] text-gray-800" style={{ color: m.color }}>
                                  {m.type.includes('Internet') ? (
                                      <span>Internet Source ({m.source})</span>
                                  ) : m.type.includes('Publication') ? (
                                      <span>Publication ({m.source})</span>
                                  ) : m.type.includes('Student') ? (
                                      <span>{m.source}</span>
                                  ) : (
                                      <span>{m.type} ({m.source})</span>
                                  )}
                                </div>
                              </div>"""

# Regex properly replace the flex-1 div
block_pattern = r'<div className="flex-1">\s*<div className="text-\[15px\] font-bold text-gray-900 underline text-blue-800" style=\{\{(.*?)\}\}>\s*\{m\.source\}\s*<\/div>\s*<div className="text-sm text-gray-500 italic mt-0.5">\s*\{m\.type\}\s*<\/div>\s*<\/div>'
text = re.sub(block_pattern, source_display, text, flags=re.DOTALL)

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'w') as f:
    f.write(text)

