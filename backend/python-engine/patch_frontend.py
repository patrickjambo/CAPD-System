with open("frontend/src/App.tsx", "r") as f:
    content = f.read()

# Add state
state_code = """  // Settings State
  const [config, setConfig] = useState({ max_payload_mb: 50, burstiness_trap: 9.5 });
  const [configStatus, setConfigStatus] = useState<string>('');
"""
content = content.replace("  // Scanner State", state_code + "\n  // Scanner State")

# Add fetchConfig
fetch_code = """
  useEffect(() => {
    if (activeTab === 'settings' && user?.role === 'admin') {
      fetch("http://localhost:8000/api/config")
        .then(r => r.json())
        .then(data => setConfig({ max_payload_mb: data.max_payload_mb, burstiness_trap: data.burstiness_trap }));
    }
  }, [activeTab, user]);

  const saveConfig = async () => {
    setConfigStatus('Saving...');
    try {
      await fetch("http://localhost:8000/api/config", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(config)
      });
      setConfigStatus('Saved successfully!');
      setTimeout(() => setConfigStatus(''), 2000);
    } catch(e) {
      setConfigStatus('Error saving');
    }
  };
"""
content = content.replace("  const handleLogin", fetch_code + "\n  const handleLogin")

# Update Settings UI
content = content.replace("""                  <select className="bg-slate-50 border border-slate-200 px-4 py-3 rounded-lg font-bold text-slate-700 w-64 outline-none">
                    <option>25 Megabytes constraint</option>
                    <option selected>50 Megabytes constraint (Active)</option>
                    <option>100 Megabytes constraint</option>
                  </select>""", """                  <select value={config.max_payload_mb} onChange={(e) => setConfig({...config, max_payload_mb: parseInt(e.target.value)})} className="bg-slate-50 border border-slate-200 px-4 py-3 rounded-lg font-bold text-slate-700 w-64 outline-none">
                    <option value={25}>25 Megabytes constraint</option>
                    <option value={50}>50 Megabytes constraint</option>
                    <option value={100}>100 Megabytes constraint</option>
                  </select>""")

content = content.replace("""                  <input type="range" min="1" max="15" defaultValue="6" className="w-full max-w-md accent-rose-600 cursor-ew-resize"/>""", """                  <input type="range" min="1" max="15" step="0.5" value={config.burstiness_trap} onChange={(e) => setConfig({...config, burstiness_trap: parseFloat(e.target.value)})} className="w-full max-w-md accent-rose-600 cursor-ew-resize"/>""")

content = content.replace("""6.0 StdVar Strict""", """{config.burstiness_trap.toFixed(1)} StdVar Strict""")

content = content.replace("""                 <button onClick={() => { alert('In this isolated demo, config saves are simulated.') }} className="px-8 py-3 bg-slate-900 text-white rounded-xl font-bold hover:shadow-lg hover:-translate-y-0.5 transition-all">Publish Global Parameters</button>""", """                 {configStatus && <span className="font-bold text-slate-500 mr-4 self-center">{configStatus}</span>}
                 <button onClick={saveConfig} className="px-8 py-3 bg-slate-900 text-white rounded-xl font-bold hover:shadow-lg hover:-translate-y-0.5 transition-all">Publish Global Parameters</button>""")

# Make upload payload limits dynamic on frontend error msg:
content = content.replace("uploadedFile.size > 50 * 1024 * 1024", "uploadedFile.size > config.max_payload_mb * 1024 * 1024")
content = content.replace("exceeds maximum allowed size of 50MB", "exceeds maximum allowed size")

with open("frontend/src/App.tsx", "w") as f:
    f.write(content)
