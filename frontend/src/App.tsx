import React, { useState, useEffect } from 'react'
import { Upload, FileText, AlertTriangle, Shield, Search, Activity, Database, Image as ImageIcon, XCircle, LogOut, Settings as SettingsIcon, Users, Download } from 'lucide-react'

// --- Types ---
interface SentenceResult {
  text: string;
  is_ai: boolean;
  is_plagiarized: boolean;
  ai_score: number;
  plagiarism_score: number;
  matched_source?: string | null;
  source_id?: number | null;
}

interface MatchSource {
  id: number;
  source: string;
  type: string;
  percentage: number;
  color: string;
}

interface TurnitinScores {
  internet: number;
  publications: number;
  student_papers: number;
}

interface AdvancedStats {
  readability_score: number;
  burstiness_variance: number;
  hybrid_entropy: number;
  repetition_index: number;
  structure_uniformity: number;
}

interface ScanResult {
  id?: number;
  filename: string;
  file_size_kb?: number;
  safeUid?: string;
  aiScore: number;
  plagiarismScore: number;
  status: 'clean' | 'mixed' | 'flagged';
  wordCount: number;
  characterCount?: number;
  turnitin_scores?: TurnitinScores;
  sentences?: SentenceResult[];
  match_overview?: MatchSource[];
  stats?: AdvancedStats;
  createdAt?: string;
}

interface UserAuth {
  username: string;
  role: 'admin' | 'lecturer';
  token: string;
}

// --- Main App Component ---
export default function App() {
  const [activeTab, setActiveTab] = useState<'scanner' | 'reports' | 'settings'>('scanner');
  // Auth State
  const [user, setUser] = useState<UserAuth | null>(null);
  const [loginForm, setLoginForm] = useState({ username: '', password: '' });
  const [loginError, setLoginError] = useState<string | null>(null);
  const [isLoggingIn, setIsLoggingIn] = useState(false);

  // Scanner State
  const [file, setFile] = useState<File | null>(null);
  const [rawText, setRawText] = useState<string>('');
  const [inputType, setInputType] = useState<'file'|'text'>('file');
  const [scanMode, setScanMode] = useState<'ai'|'plag'|'originality'>('originality');
  const [result, setResult] = useState<ScanResult | null>(null);
  const [originalResult] = useState<ScanResult | null>(null);
  const [isScanning, setIsScanning] = useState(false);
  const [isDownloadingPdf, setIsDownloadingPdf] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Turnitin Toggles
  const [excludeQuotes, setExcludeQuotes] = useState(false);
  const [excludeBiblio, setExcludeBiblio] = useState(false);
  const [excludeSmallMatches, setExcludeSmallMatches] = useState(false);

  // Reports State
  const [reports, setReports] = useState<ScanResult[]>([]);
  const [isLoadingReports, setIsLoadingReports] = useState(false);

  useEffect(() => {
    // Check local storage for session
    const stored = localStorage.getItem('capd_user');
    if (stored) {
      setUser(JSON.parse(stored));
    }
  }, []);

  useEffect(() => {
    if (user && activeTab === 'reports') {
      fetchReports();
    }
  }, [activeTab, user]);


  // Trigger Recalculate
  useEffect(() => {
    if (!originalResult) return;
    
    const triggerRecalculate = async () => {
      try {
        const res = await fetch('/api/recalculate', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${localStorage.getItem('token')}`
          },
          body: JSON.stringify({
            exclude_quotes: excludeQuotes,
            exclude_bibliography: excludeBiblio,
            min_match_words: excludeSmallMatches ? 8 : 0,
            results: originalResult // always use original to filter
          })
        });
        
        if (res.ok) {
          const newData = await res.json();
          setResult(newData);
        }
      } catch (err) {
        console.error("Recalculate failed", err);
      }
    };
    
    triggerRecalculate();
  }, [excludeQuotes, excludeBiblio, excludeSmallMatches]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoggingIn(true);
    setLoginError(null);
    try {
      const response = await fetch("/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(loginForm)
      });
      if (!response.ok) throw new Error("Invalid username or password");
      const data = await response.json();
      const userData: UserAuth = { username: data.username, role: data.role, token: data.token };
      setUser(userData);
      localStorage.setItem('capd_user', JSON.stringify(userData));
      setActiveTab('scanner');
    } catch (err: any) {
      setLoginError(err.message);
    } finally {
      setIsLoggingIn(false);
    }
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem('capd_user');
    setResult(null);
    setFile(null);
  };

  const fetchReports = async () => {
    setIsLoadingReports(true);
    try {
      const response = await fetch("/api/reports");
      if (response.ok) {
        const data = await response.json();
        setReports(data);
      }
    } catch (error) {
      console.error("Failed to load reports", error);
    } finally {
      setIsLoadingReports(false);
    }
  };

  
  // Download true PDF
    const downloadTruePdf = async () => {
      if ((!file && !rawText) || !result || isDownloadingPdf) return;
      setIsDownloadingPdf(true);
      try {
        const formData = new FormData();
        if (file) {
          formData.append('file', file);
        } else {
          const textBlob = new Blob([rawText], { type: 'text/plain' });
          formData.append('file', textBlob, 'pasted_text.txt');
        }
        formData.append('results_json', JSON.stringify(result));
        
        const res = await fetch('/api/export_pdf', {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`
          },
          body: formData
        });
        
        if (!res.ok) throw new Error('PDF Generation failed: ' + res.statusText);
        
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = `ORIGINALITY_REPORT_${result.filename || 'Scan'}.pdf`;
        document.body.appendChild(a);
        a.click();
        
        // Cleanup
        setTimeout(() => {
          document.body.removeChild(a);
          window.URL.revokeObjectURL(url);
        }, 100);
      } catch(err: any) {
        console.error(err);
        alert('Failed to generate PDF map. Falling back to local print.');
        window.print();
      } finally {
        setIsDownloadingPdf(false);
      }
    };  const exportCSV = () => {
    if (reports.length === 0) return;
    const headers = "ID,Filename,Status,AI Score,Plagiarism Score,Context Words,Date\n";
    const rows = reports.map(r => `${r.id},"${r.filename}",${r.status},${r.aiScore}%,${r.plagiarismScore}%,${r.wordCount},"${new Date(r.createdAt!).toLocaleString()}"`).join("\n");
    const blob = new Blob([headers + rows], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.setAttribute('hidden', '');
    a.setAttribute('href', url);
    a.setAttribute('download', `CAPD_Ledger_Export_${new Date().toISOString().split('T')[0]}.csv`);
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  };

  const handleUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const uploadedFile = e.target.files[0];
      if (uploadedFile.size > 50 * 1024 * 1024) {
        setError("File exceeds maximum allowed size of 50MB. Please truncate the submission.");
        setFile(null);
        return;
      }
      setFile(uploadedFile);
      setError(null);
    }
  };

  const scanDocument = async () => {
    if (inputType === 'file' && !file) return;
    if (inputType === 'text' && !rawText.trim()) return;
    
    setIsScanning(true);
    setError(null);

    const formData = new FormData();
    if (inputType === 'file' && file) {
      formData.append("file", file);
    } else if (inputType === 'text' && rawText.trim()) {
      formData.append("raw_text", rawText);
    }

    try {
      const response = await fetch("/api/scan", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        if(response.status === 413) throw new Error("File too large (Over 50MB)");
        throw new Error("Failed to scan document due to backend payload limits.");
      }

      const data: ScanResult = await response.json();
      setResult(data);
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Backend not reachable. Ensure FastAPI is running port 8000.");
    } finally {
      setIsScanning(false);
    }
  };


  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'clean': return <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider shadow-sm border border-green-200">Original</span>;
      case 'mixed': return <span className="bg-orange-100 text-orange-700 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider shadow-sm border border-orange-200">Review</span>;
      case 'flagged': return <span className="bg-rose-100 text-rose-700 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider shadow-sm border border-rose-200">Flagged</span>;
      default: return null;
    }
  };


  // --- LOGIN SCREEN ---
  if (!user) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
        <div className="w-full max-w-[1000px] bg-white rounded-3xl overflow-hidden shadow-2xl flex flex-col md:flex-row min-h-[600px]">
          {/* Left Hero */}
          <div className="md:w-1/2 bg-slate-900 p-12 flex flex-col justify-between relative overflow-hidden">
            <div className="absolute top-0 right-0 p-8 opacity-10">
              <Shield className="w-64 h-64 text-white" />
            </div>
            <div className="relative z-10">
              <div className="flex items-center gap-3 mb-8">
                <Shield className="w-10 h-10 text-blue-500" />
                <h1 className="text-3xl font-bold text-white tracking-tight">CAPD<span className="text-blue-500 font-black">.sys</span></h1>
              </div>
              <h2 className="text-4xl font-black text-white leading-tight mb-6">Securing Academic Integrity.</h2>
              <p className="text-slate-400 text-lg leading-relaxed">Enterprise-grade multi-tenant plagiarism and AI-generative syntax detection portal.</p>
            </div>
            <div className="relative z-10 grid grid-cols-2 gap-4 mt-12">
              <div className="border border-slate-700/50 p-4 rounded-xl bg-slate-800/30 backdrop-blur">
                <Users className="w-6 h-6 text-blue-400 mb-2"/>
                <p className="text-white font-bold text-sm">Lecturer Login</p>
                <p className="text-slate-500 text-xs">user: lecturer<br/>pass: lecturer123</p>
              </div>
              <div className="border border-slate-700/50 p-4 rounded-xl bg-slate-800/30 backdrop-blur">
                <SettingsIcon className="w-6 h-6 text-rose-400 mb-2"/>
                <p className="text-white font-bold text-sm">Admin Login</p>
                <p className="text-slate-500 text-xs">user: admin<br/>pass: admin123</p>
              </div>
            </div>
          </div>
          
          {/* Right Form */}
          <div className="md:w-1/2 p-12 flex flex-col justify-center bg-white">
            <h3 className="text-3xl font-black text-slate-800 mb-2">Welcome Back</h3>
            <p className="text-slate-500 mb-8 font-medium">Authenticate to access the telemetry engine.</p>
            {loginError && (
              <div className="bg-rose-50 border-l-4 border-rose-500 p-4 rounded-r-xl mb-6 flex items-center gap-3">
                <AlertTriangle className="text-rose-500 w-5 h-5 flex-shrink-0" />
                <p className="text-rose-800 font-medium text-sm">{loginError}</p>
              </div>
            )}
            <form onSubmit={handleLogin} className="space-y-5">
              <div>
                <label className="block text-xs font-black text-slate-500 uppercase tracking-widest mb-2">Institution Username</label>
                <input required type="text" value={loginForm.username} onChange={e => setLoginForm({...loginForm, username: e.target.value})} className="w-full px-5 py-4 bg-slate-50 border border-slate-200 rounded-xl focus:ring-4 focus:ring-blue-100 focus:border-blue-500 transition-all font-medium text-slate-800 outline-none" placeholder="e.g. admin or lecturer"/>
              </div>
              <div>
                <label className="block text-xs font-black text-slate-500 uppercase tracking-widest mb-2">Secure Password</label>
                <input required type="password" value={loginForm.password} onChange={e => setLoginForm({...loginForm, password: e.target.value})} className="w-full px-5 py-4 bg-slate-50 border border-slate-200 rounded-xl focus:ring-4 focus:ring-blue-100 focus:border-blue-500 transition-all font-medium text-slate-800 outline-none" placeholder="••••••••"/>
              </div>
              <button disabled={isLoggingIn} type="submit" className="w-full bg-slate-900 text-white rounded-xl py-4 font-black text-lg hover:bg-blue-600 hover:shadow-lg transition-all flex items-center justify-center gap-2 mt-4">
                {isLoggingIn ? <Activity className="w-6 h-6 animate-spin"/> : 'Secure Login'}
              </button>
            </form>
          </div>
        </div>
      </div>
    );
  }

  // --- DASHBOARD UI ---
  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <header className="bg-white shadow-sm border-b border-slate-200 sticky top-0 z-30 print:hidden">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Shield className="w-8 h-8 text-blue-600" />
            <h1 className="text-xl font-bold text-slate-800 tracking-tight">CAPD<span className="text-blue-600 font-black">.sys</span>
              <span className={`text-xs ml-2 px-2 py-1 rounded-md uppercase font-black tracking-wider ${user.role === 'admin' ? 'bg-rose-100 text-rose-700' : 'bg-slate-100 text-slate-500'}`}>
                {user.role} Account
              </span>
            </h1>
          </div>
          
          <nav className="flex gap-2">
            <button onClick={() => setActiveTab('scanner')} className={`px-4 py-2 rounded-lg text-sm font-semibold transition-all flex items-center gap-2 ${activeTab === 'scanner' ? 'bg-slate-100 text-blue-700 shadow-sm' : 'text-slate-600 hover:bg-slate-50'}`}>
              <Activity className="w-4 h-4" /> Engine
            </button>
            <button onClick={() => setActiveTab('reports')} className={`px-4 py-2 rounded-lg text-sm font-semibold transition-all flex items-center gap-2 ${activeTab === 'reports' ? 'bg-slate-100 text-blue-700 shadow-sm' : 'text-slate-600 hover:bg-slate-50'}`}>
              <Database className="w-4 h-4" /> LEDGER
            </button>
            
            {user.role === 'admin' && (
              <button onClick={() => setActiveTab('settings')} className={`px-4 py-2 rounded-lg text-sm font-semibold transition-all flex items-center gap-2 ${activeTab === 'settings' ? 'bg-slate-100 text-blue-700 shadow-sm' : 'text-slate-600 hover:bg-slate-50'}`}>
                <SettingsIcon className="w-4 h-4" /> Config
              </button>
            )}

            <div className="w-px h-6 bg-slate-200 mx-2 self-center"></div>
            <button onClick={handleLogout} className="px-3 py-2 rounded-lg text-sm font-semibold text-rose-600 hover:bg-rose-50 transition-all flex items-center gap-2">
              <LogOut className="w-4 h-4 text-rose-500" />
            </button>
          </nav>
        </div>
      </header>

      {error && (
        <div className="max-w-4xl mx-auto mt-6 px-4 animate-in slide-in-from-top-4">
          <div className="bg-rose-50 border-l-4 border-rose-500 p-4 rounded-r-xl shadow-sm flex items-center gap-3">
            <AlertTriangle className="text-rose-500 w-5 h-5 flex-shrink-0" />
            <p className="text-rose-800 font-medium text-sm flex-1">{error}</p>
            <button onClick={() => setError(null)} className="text-rose-400 hover:text-rose-600">
              <XCircle className="w-5 h-5"/>
            </button>
          </div>
        </div>
      )}

      {/* Print Only Header */}
      <div className="hidden print:block mb-8 pb-4 border-b-2 border-slate-800">
        <div className="flex items-center gap-3 mb-2">
          <Shield className="w-10 h-10 text-black" />
          <h1 className="text-3xl font-black text-black">CAPD System - Advanced Telemetry Report</h1>
        </div>
        <p className="text-slate-600 font-bold">Analysis Execution Date: {new Date().toLocaleString()} | Evaluator: {user.username}</p>
      </div>

      <main className="max-w-6xl mx-auto w-full px-4 py-10 flex-1 flex flex-col print:p-0 print:py-0">
        
        {/* TAB 1: SCANNER */}
        {activeTab === 'scanner' && (
          <div className="fade-in">
              <div className="flex justify-center gap-4 mb-4 relative z-20 print:hidden">
                <button onClick={() => setScanMode('ai')} className={`px-6 py-2.5 text-[15px] font-bold rounded-xl shadow-sm transition-all ${scanMode === 'ai' ? 'bg-white border text-slate-900 shadow-md transform -translate-y-1' : 'bg-slate-50/80 border text-slate-500 hover:bg-white/90 hover:text-slate-800 backdrop-blur-sm'}`}>AI detector</button>
                <button onClick={() => setScanMode('plag')} className={`px-6 py-2.5 text-[15px] font-bold rounded-xl shadow-sm transition-all ${scanMode === 'plag' ? 'bg-white border text-slate-900 shadow-md transform -translate-y-1' : 'bg-slate-50/80 border text-slate-500 hover:bg-white/90 hover:text-slate-800 backdrop-blur-sm'}`}>Plagiarism detector</button>
                <button onClick={() => setScanMode('originality')} className={`px-6 py-2.5 text-[15px] font-bold rounded-xl shadow-sm transition-all ${scanMode === 'originality' ? 'bg-white border text-slate-900 shadow-md transform -translate-y-1' : 'bg-slate-50/80 border text-slate-500 hover:bg-white/90 hover:text-slate-800 backdrop-blur-sm'}`}>Originality Report</button>
              </div>
            {!result ? (
              <div className="max-w-4xl mx-auto mt-6 print:hidden">
                <div className="text-center mb-12">
                  <h2 className="text-5xl font-extrabold text-slate-900 mb-6 tracking-tight">
                    Advanced AI Telemetry
                  </h2>
                  <p className="text-slate-600 max-w-2xl mx-auto text-lg leading-relaxed">
                    Deploying the 4-Pillar Framework: Burstiness Variance, N-Gram Hybrid Entropy, Trigram Repetition Penalty, and Syntactic Clause Uniformity.
                  </p>
                </div>
                <div className="flex bg-slate-100 p-1 rounded-xl w-full max-w-sm mx-auto mb-8 relative z-20">
                  <button onClick={() => setInputType('file')} className={`flex-1 py-3 text-sm font-bold rounded-lg transition-all ${inputType === 'file' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-500 hover:text-slate-700'}`}>Upload File / Photo</button>
                  <button onClick={() => setInputType('text')} className={`flex-1 py-3 text-sm font-bold rounded-lg transition-all ${inputType === 'text' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-500 hover:text-slate-700'}`}>Paste Text</button>
                </div>

                <div className="bg-white rounded-[3xl] shadow-lg border border-slate-200 p-8 sm:p-12 pt-16 relative z-10">
                  {inputType === 'file' ? (
                    <div className={`border-2 border-dashed ${file ? 'border-blue-500 bg-blue-50/50' : 'border-slate-300 bg-slate-50/50 hover:bg-slate-100'} rounded-3xl p-16 flex flex-col items-center justify-center transition-all relative min-h-[350px] shadow-inner`}>
                      <input type="file" className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" onChange={handleUpload} accept=".txt,.pdf,.docx,.png,.jpg,.jpeg"/>
                      <div className={`absolute top-4 right-4 px-4 py-1.5 rounded-full text-xs font-black shadow-md uppercase tracking-wider ${file ? 'bg-blue-600 text-white translate-y-0 opacity-100' : 'opacity-0 -translate-y-4'} transition-all duration-500`}>
                        Payload Staged
                      </div>
                      {file && file.type.includes('image') ? <ImageIcon className="w-16 h-16 mb-6 text-blue-600 drop-shadow-xl" /> : <Upload className={`w-16 h-16 mb-6 transition-colors ${file ? 'text-blue-600 drop-shadow-xl' : 'text-slate-400'}`} />}
                      <h3 className="text-2xl font-black text-slate-800 mb-3 z-0 text-center">{file ? file.name : 'Drag & Drop Academic File'}</h3>
                      <p className="text-base font-medium text-slate-500 mb-10 z-0 text-center max-w-md">{file ? `${(file.size / 1024).toFixed(1)} KB mapped for n-gram analysis.` : 'Supports Docs, PDFs, TXT, and screenshots (.png, .jpg)'}</p>
                      <button onClick={(e) => { e.preventDefault(); e.stopPropagation(); scanDocument(); }} disabled={(!file) || isScanning} className={`relative z-20 flex items-center justify-center gap-3 px-10 py-4 rounded-2xl font-black text-lg text-white transition-all shadow-lg group w-full sm:w-auto ${!file ? 'opacity-0 translate-y-8 scale-95 pointer-events-none' : 'opacity-100 translate-y-0 scale-100 bg-slate-900 hover:bg-blue-700 hover:shadow-2xl hover:-translate-y-1'}`}>
                        {isScanning ? <><Activity className="w-6 h-6 animate-spin" /> Calculating Telemetry...</> : <><Search className="w-6 h-6 group-hover:rotate-12 transition-transform" /> Engage 4-Pillar Scan</>}
                      </button>
                    </div>
                  ) : (
                    <div className="relative group bg-white border-2 border-slate-300 rounded-[2rem] p-6 transition-all duration-300 shadow-sm focus-within:border-blue-500 focus-within:shadow-md">
                      <textarea 
                        value={rawText}
                        onChange={(e) => setRawText(e.target.value)}
                        placeholder="Paste unstructured text here for Deep AI & Plagiarism telemetry... (e.g. copied from a website, essay, or raw strings)"
                        className="w-full h-64 bg-transparent outline-none resize-none text-slate-700 font-medium text-lg placeholder:text-slate-400"
                      />
                      <div className="flex justify-between items-center mt-4 border-t border-slate-100 pt-4 cursor-default">
                        <span className="text-sm font-bold text-slate-400 tracking-wider uppercase">{rawText.split(/\s+/).filter(w => w.length > 0).length} Words</span>
                        <button onClick={(e) => { e.preventDefault(); e.stopPropagation(); scanDocument(); }} disabled={!rawText.trim() || isScanning} className={`relative z-20 flex items-center justify-center gap-3 px-8 py-3 rounded-xl font-black text-white transition-all shadow-lg group ${!rawText.trim() || isScanning ? 'opacity-50 pointer-events-none bg-slate-400' : 'bg-slate-900 hover:bg-blue-700 hover:-translate-y-0.5'}`}>
                          {isScanning ? <><Activity className="w-6 h-6 animate-spin" /> Calculating...</> : <><Search className="w-5 h-5 group-hover:rotate-12 transition-transform" /> Scan Paste Text</>}
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ) : (
                                          <div className="bg-[#f2f2f2] fade-in relative mt-4 print:bg-white print:m-0 print:p-0">
                
                {/* INTERACTIVE CONTROLS (Hidden in print) */}
                                <div className="bg-slate-900 p-4 flex justify-between items-center rounded-t-xl print:hidden text-white font-medium text-sm">
                    <div className="flex items-center gap-6 ml-4">
                        <div className="flex items-center gap-2 font-bold"><SettingsIcon className="w-5 h-5"/> Document Viewer</div>
                        <label className="flex items-center gap-2 cursor-pointer"><input type="checkbox" checked={excludeQuotes} onChange={e => setExcludeQuotes(e.target.checked)} className="rounded text-blue-600 focus:ring-blue-500 w-4 h-4"/> Exclude quotes</label>
                        <label className="flex items-center gap-2 cursor-pointer"><input type="checkbox" checked={excludeBiblio} onChange={e => setExcludeBiblio(e.target.checked)} className="rounded text-blue-600 focus:ring-blue-500 w-4 h-4"/> Exclude bibliography</label>
                        <label className="flex items-center gap-2 cursor-pointer"><input type="checkbox" checked={excludeSmallMatches} onChange={e => setExcludeSmallMatches(e.target.checked)} className="rounded text-blue-600 focus:ring-blue-500 w-4 h-4"/> Exclude matches &lt; 8 words</label>
                    </div>
                    <div className="flex gap-3">
                        <button onClick={downloadTruePdf} disabled={isDownloadingPdf} className={`font-bold shadow-sm px-4 py-2 rounded flex items-center gap-2 transition-all ${isDownloadingPdf ? 'bg-slate-200 text-slate-500 cursor-not-allowed' : 'text-slate-800 bg-white hover:bg-slate-50'}`}>
                          {isDownloadingPdf ? <Activity className="w-4 h-4 animate-spin" /> : <Download className="w-4 h-4" />}
                          {isDownloadingPdf ? 'Generating PDF (Wait)....' : 'Download PDF'}
                        </button>
                      <button onClick={() => { setResult(null); setFile(null); setRawText(''); }} className="font-bold text-white bg-slate-700 hover:bg-rose-600 px-4 py-2 rounded flex items-center gap-2"><XCircle className="w-4 h-4" /> Close Report</button>
                    </div>
                </div>

                                {/* CONDITIONAL RENDER BASED ON SCAN MODE */}
                  {scanMode === 'ai' && (
                    <div className="bg-white rounded-3xl shadow-sm border border-slate-200 p-8 mb-8">
                      <h2 className="text-2xl font-bold text-slate-800 mb-6 flex items-center gap-3">
                        <Activity className="w-8 h-8 text-blue-600" /> AI Telemetry Analysis
                      </h2>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                        <div className="bg-slate-50 p-6 rounded-2xl border border-slate-100 flex flex-col items-center justify-center text-center">
                          <div className="text-5xl font-black text-blue-600 mb-2">{result.aiScore}%</div>
                          <div className="text-sm font-bold text-slate-500 uppercase tracking-wider">AI Probability Score</div>
                        </div>
                        <div className="bg-slate-50 p-6 rounded-2xl border border-slate-100">
                          <h3 className="font-bold text-slate-700 mb-4 text-sm uppercase tracking-wider">4-Pillar Breakdown</h3>
                          <div className="space-y-3">
                            <div>
                              <div className="flex justify-between text-xs font-bold text-slate-500 mb-1">
                                <span>Burstiness Variance</span>
                                <span>{result.stats?.burstiness_variance || 0}/10</span>
                              </div>
                              <div className="h-2 bg-slate-200 rounded-full overflow-hidden">
                                <div className="h-full bg-indigo-500" style={{ width: `${(result.stats?.burstiness_variance || 0) * 10}%` }}></div>
                              </div>
                            </div>
                            <div>
                              <div className="flex justify-between text-xs font-bold text-slate-500 mb-1">
                                <span>N-Gram Hybrid Entropy</span>
                                <span>{result.stats?.hybrid_entropy || 0}/10</span>
                              </div>
                              <div className="h-2 bg-slate-200 rounded-full overflow-hidden">
                                <div className="h-full bg-violet-500" style={{ width: `${(result.stats?.hybrid_entropy || 0) * 10}%` }}></div>
                              </div>
                            </div>
                            <div>
                              <div className="flex justify-between text-xs font-bold text-slate-500 mb-1">
                                <span>Trigram Repetition</span>
                                <span>{result.stats?.repetition_index || 0}/10</span>
                              </div>
                              <div className="h-2 bg-slate-200 rounded-full overflow-hidden">
                                <div className="h-full bg-purple-500" style={{ width: `${(result.stats?.repetition_index || 0) * 10}%` }}></div>
                              </div>
                            </div>
                          </div>
                        </div>
                      </div>
                      
                      <div className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                        <h3 className="text-sm font-bold text-slate-800 uppercase tracking-wider mb-4 border-b pb-2">Annotated Text</h3>
                        <div className="text-[14px] leading-relaxed text-slate-700 font-serif">
                          {result.sentences?.map((s, i) => (
                            <span key={i} className={`px-1 rounded ${s.is_ai ? 'bg-indigo-100/80 text-indigo-900 border-b border-indigo-300' : ''}`}>
                              {s.text}{' '}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  )}

                  {scanMode === 'plag' && (
                    <div className="bg-white rounded-3xl shadow-sm border border-slate-200 p-8 mb-8">
                       <h2 className="text-2xl font-bold text-slate-800 mb-6 flex items-center gap-3">
                        <Search className="w-8 h-8 text-rose-600" /> Plagiarism Detection
                      </h2>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                        <div className="col-span-1 bg-slate-50 p-6 rounded-2xl border border-slate-100 flex flex-col items-center justify-center text-center">
                          <div className={`text-6xl font-black mb-2 ${result.plagiarismScore > 20 ? 'text-rose-600' : result.plagiarismScore > 0 ? 'text-orange-500' : 'text-emerald-500'}`}>
                            {result.plagiarismScore}%
                          </div>
                          <div className="text-sm font-bold text-slate-500 uppercase tracking-wider">Similarity Index</div>
                        </div>
                        <div className="col-span-2 bg-slate-50 p-6 rounded-2xl border border-slate-100 max-h-[250px] overflow-y-auto">
                          <h3 className="font-bold text-slate-700 mb-4 text-sm uppercase tracking-wider sticky top-0 bg-slate-50 pb-2">Primary Sources</h3>
                          <div className="space-y-2">
                             {result.match_overview?.length ? result.match_overview.map((m, i) => (
                               <div key={i} className="flex justify-between items-center text-sm p-3 bg-white border border-slate-100 rounded-lg shadow-sm">
                                 <div className="flex items-center gap-3 truncate pr-4">
                                    <span className="font-black text-xs px-2 py-1 rounded" style={{ backgroundColor: `${m.color}20`, color: m.color }}>{m.id}</span>
                                    <span className="truncate text-slate-600 font-medium">{m.source}</span>
                                 </div>
                                 <span className="font-bold text-slate-800 whitespace-nowrap">{m.percentage}%</span>
                               </div>
                             )) : <div className="text-slate-400 italic text-center py-4">No matching sources found.</div>}
                          </div>
                        </div>
                      </div>

                      <div className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                        <h3 className="text-sm font-bold text-slate-800 uppercase tracking-wider mb-4 border-b pb-2">Annotated Text</h3>
                        <div className="text-[14px] leading-relaxed text-slate-700 font-serif">
                          {result.sentences?.map((s, i) => {
                             if (!s.is_plagiarized) return <span key={i}>{s.text} </span>;
                             const source = result.match_overview?.find(m => m.id === s.source_id);
                             const color = source?.color || '#eab308';
                             
                             const isContinuation = i > 0 && 
                              result.sentences![i-1].is_plagiarized === s.is_plagiarized && 
                              result.sentences![i-1].source_id === s.source_id;
                              
                             return (
                               <span key={i} className={`px-1 relative group cursor-help transition-colors ${isContinuation ? "" : "rounded-l"} ${(i < result.sentences!.length - 1 && result.sentences![i+1].source_id === s.source_id) ? "" : "rounded-r"}`} style={{ backgroundColor: `${color}30`, color: color }}>
                                 {!isContinuation && (
                                   <span className="absolute -top-1 -right-1 text-[8px] font-black text-white w-3 h-3 flex items-center justify-center rounded-full z-10" style={{ backgroundColor: color }}>
                                     {s.source_id}
                                   </span>
                                 )}
                                 {s.text}{' '}
                               </span>
                             );
                          })}
                        </div>
                      </div>
                    </div>
                  )}

                  {scanMode === 'originality' && (
                  <div className="font-sans text-black max-w-[850px] mx-auto bg-white shadow-[0_4px_20px_rgba(0,0,0,0.1)] print:shadow-none print:max-w-none">                  {/* COVER PAGE (Summary Report) */}
                  <div className="p-12 md:p-16" style={{ fontFamily: 'Arial, sans-serif' }}>
                      <div className="flex justify-between text-[11px] text-gray-500 mb-12">
                          <span>CAPD System</span>
                          <span>{new Date().toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' })}</span>
                      </div>

                      <div className="text-center mb-12">
                          <h2 className="text-4xl font-bold tracking-tight mb-2 text-black">ORIGINALITY REPORT</h2>
                          <p className="text-lg text-gray-600">{user.username} &bull; Document Analysis</p>
                      </div>

                      {/* Metadata Row */}
                      <div className="grid grid-cols-2 gap-4 mb-16 text-sm text-gray-800">
                          <div className="flex flex-col border-t border-gray-300 pt-2">
                              <span className="text-[11px] text-gray-500 tracking-widest uppercase">Submission date</span>
                              <span className="font-bold mt-1">{new Date().toLocaleString('en-US', { month: 'short', day: 'numeric', year: 'numeric', hour: 'numeric', minute: '2-digit', hour12: true })}</span>
                          </div>
                          <div className="flex flex-col border-t border-gray-300 pt-2">
                              <span className="text-[11px] text-gray-500 tracking-widest uppercase">Word count</span>
                              <span className="font-bold mt-1">{result.wordCount.toLocaleString()}</span>
                          </div>
                          <div className="flex flex-col border-t border-gray-300 pt-2">
                              <span className="text-[11px] text-gray-500 tracking-widest uppercase">Submission ID</span>
                              <span className="font-bold mt-1">{result.safeUid || 'SYS' + Date.now().toString().slice(-6)}</span>
                          </div>
                          <div className="flex flex-col border-t border-gray-300 pt-2">
                              <span className="text-[11px] text-gray-500 tracking-widest uppercase">Character count</span>
                              <span className="font-bold mt-1">{result.characterCount ? result.characterCount.toLocaleString() : (result.wordCount * 6).toLocaleString()}</span>
                          </div>
                          <div className="flex flex-col border-t border-gray-300 pt-2 col-span-2">
                              <span className="text-[11px] text-gray-500 tracking-widest uppercase">File name</span>
                              <span className="font-bold mt-1">{result.filename}</span>
                          </div>
                      </div>

                      {/* Four Score Cards Row */}
                      <div className="flex flex-row justify-between gap-4 mb-12 border-b border-gray-300 pb-8">
                        <div className="flex-1 flex flex-col items-center justify-center p-6 border border-gray-200 bg-white" style={{ borderTop: `4px solid ${result.plagiarismScore < 25 ? '#2E7D32' : result.plagiarismScore < 50 ? '#F57C00' : result.plagiarismScore < 75 ? '#D84315' : '#B71C1C'}` }}>
                          <div className="text-[11px] tracking-widest text-gray-500 font-bold mb-4">SIMILARITY INDEX</div>
                          <div className="text-6xl font-bold" style={{ fontWeight: 'normal', color: result.plagiarismScore < 25 ? '#2E7D32' : result.plagiarismScore < 50 ? '#F57C00' : result.plagiarismScore < 75 ? '#D84315' : '#B71C1C' }}>
                            {result.plagiarismScore}%
                          </div>
                        </div>
                        <div className="flex-1 flex flex-col items-center justify-center p-4 border border-gray-200 bg-white" style={{ borderTop: `4px solid ${(result.turnitin_scores?.internet ?? 0) < 25 ? '#2E7D32' : (result.turnitin_scores?.internet ?? 0) < 50 ? '#F57C00' : (result.turnitin_scores?.internet ?? 0) < 75 ? '#D84315' : '#B71C1C'}` }}>
                          <div className="text-[10px] tracking-widest text-gray-500 font-bold mb-2">INTERNET SOURCES</div>
                          <div className="text-4xl font-bold" style={{ fontWeight: 'normal', color: (result.turnitin_scores?.internet ?? 0) < 25 ? '#2E7D32' : (result.turnitin_scores?.internet ?? 0) < 50 ? '#F57C00' : (result.turnitin_scores?.internet ?? 0) < 75 ? '#D84315' : '#B71C1C' }}>
                            {result.turnitin_scores?.internet || 0}%
                          </div>
                        </div>
                        <div className="flex-1 flex flex-col items-center justify-center p-4 border border-gray-200 bg-white" style={{ borderTop: `4px solid ${(result.turnitin_scores?.publications ?? 0) < 25 ? '#2E7D32' : (result.turnitin_scores?.publications ?? 0) < 50 ? '#F57C00' : (result.turnitin_scores?.publications ?? 0) < 75 ? '#D84315' : '#B71C1C'}` }}>
                          <div className="text-[10px] tracking-widest text-gray-500 font-bold mb-2">PUBLICATIONS</div>
                          <div className="text-4xl font-bold" style={{ fontWeight: 'normal', color: (result.turnitin_scores?.publications ?? 0) < 25 ? '#2E7D32' : (result.turnitin_scores?.publications ?? 0) < 50 ? '#F57C00' : (result.turnitin_scores?.publications ?? 0) < 75 ? '#D84315' : '#B71C1C' }}>
                            {result.turnitin_scores?.publications || 0}%
                          </div>
                        </div>
                        <div className="flex-1 flex flex-col items-center justify-center p-4 border border-gray-200 bg-white" style={{ borderTop: `4px solid ${(result.turnitin_scores?.student_papers ?? 0) < 25 ? '#2E7D32' : (result.turnitin_scores?.student_papers ?? 0) < 50 ? '#F57C00' : (result.turnitin_scores?.student_papers ?? 0) < 75 ? '#D84315' : '#B71C1C'}` }}>
                          <div className="text-[10px] tracking-widest text-gray-500 font-bold mb-2">STUDENT PAPERS</div>
                          <div className="text-4xl font-bold" style={{ fontWeight: 'normal', color: (result.turnitin_scores?.student_papers ?? 0) < 25 ? '#2E7D32' : (result.turnitin_scores?.student_papers ?? 0) < 50 ? '#F57C00' : (result.turnitin_scores?.student_papers ?? 0) < 75 ? '#D84315' : '#B71C1C' }}>
                            {result.turnitin_scores?.student_papers || 0}%
                          </div>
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
                                {idx + 1}
                              </div>
                                                            <div className="flex-1">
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

                  {/* DOCUMENT VIEW */}
                  <div className="p-12 md:p-16 min-h-[1056px] text-justify text-[15px] leading-loose relative print:break-before-page border-t border-slate-200 print:border-none" style={{ fontFamily: 'Arial, sans-serif' }}>
                      {result.sentences?.map((s, idx) => {
                        let bgColor = 'transparent';
                        let textColor = 'inherit';
                        let badge = null;
                        
                        // Check if previous sentence has the exact same source to implement Block-Level Grouping
                        const isContinuation = idx > 0 && 
                          result.sentences![idx-1].is_plagiarized === s.is_plagiarized && 
                          result.sentences![idx-1].source_id === s.source_id &&
                          result.sentences![idx-1].is_ai === s.is_ai;

                        if (s.is_plagiarized && s.source_id) {
                          const matchItem = result.match_overview?.find(m => m.id === s.source_id);
                          if (matchItem) {
                            bgColor = `${matchItem.color}35`; // 35% opacity hex
                            textColor = '#1e293b';
                            if (!isContinuation) {
                              badge = <sup className="font-bold text-[8px] ml-1 mr-0.5 rounded-sm shadow-sm leading-none" style={{color: 'white', backgroundColor: matchItem.color, padding: '2px 4px', position: 'relative', top: '-0.8em', display: 'inline-block'}}>{s.source_id}</sup>;
                            }
                          }
                        } else if (s.is_ai) {
                          bgColor = `rgba(239, 68, 68, 0.15)`;
                          if (!isContinuation) {
                            badge = <sup className="font-black text-[10px] bg-rose-500 text-white px-1 ml-1 rounded-sm shadow-sm relative -top-2 mr-1">AI</sup>;
                          }
                        }

                        // Adjusting padding slightly so the highlights touch if they are part of a block
                        return (
                          <span key={idx} style={{ backgroundColor: bgColor, color: textColor }} className={`transition-colors duration-200 ${(s.is_plagiarized || s.is_ai) ? "inline" : ""} ${isContinuation ? "" : "rounded-l-sm"} ${(idx < result.sentences!.length - 1 && result.sentences![idx+1].source_id === s.source_id) ? "" : "rounded-r-sm"}`}>
                            {badge}{s.text}{' '}
                          </span>
                        );
                        })}
                    </div>

                  </div>
                  )}
                </div>
              )}
            </div>
          )}        {/* TAB 2: REPORTS */}
        {activeTab === 'reports' && (
          <div className="fade-in max-w-5xl mx-auto w-full mt-6">
            <div className="bg-white rounded-[2rem] shadow-sm border border-slate-200 overflow-hidden">
              <div className="p-8 border-b border-slate-200 flex justify-between items-center">
                <h2 className="text-2xl font-black text-slate-900">Scan Ledger</h2>
                <button onClick={exportCSV} className="bg-slate-900 hover:bg-slate-800 text-white px-4 py-2 rounded-lg font-bold flex items-center gap-2">
                  <Download className="w-4 h-4" /> Export CSV
                </button>
              </div>
              <div className="p-8">
                {isLoadingReports ? (
                  <div className="text-center py-10">
                    <Activity className="w-8 h-8 animate-spin mx-auto text-blue-500 mb-4" />
                    <p className="text-slate-500 font-medium">Loading ledger records...</p>
                  </div>
                ) : reports.length === 0 ? (
                  <div className="text-center py-10">
                    <p className="text-slate-500 font-medium">No records found matching your query scope.</p>
                  </div>
                ) : (
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500 text-sm">
                        <th className="pb-4 font-bold">Document</th>
                        <th className="pb-4 font-bold">Status</th>
                        <th className="pb-4 font-bold">AI Flag</th>
                        <th className="pb-4 font-bold">Plagiarism</th>
                        <th className="pb-4 font-bold">Words</th>
                        <th className="pb-4 font-bold">Date</th>
                      </tr>
                    </thead>
                    <tbody>
                      {reports.map((r, i) => (
                        <tr key={i} className="border-b border-slate-100 hover:bg-slate-50 transition-colors">
                          <td className="py-4 font-bold text-slate-900 flex items-center gap-2">
                            <FileText className="w-4 h-4 text-slate-400" />
                            {r.filename}
                          </td>
                          <td className="py-4">{getStatusBadge(r.status)}</td>
                          <td className="py-4 font-bold text-rose-600">{r.aiScore}%</td>
                          <td className="py-4 font-bold text-rose-600">{r.plagiarismScore}%</td>
                          <td className="py-4 font-bold text-slate-600">{r.wordCount}</td>
                          <td className="py-4 font-bold text-slate-600">{r.createdAt ? new Date(r.createdAt).toLocaleDateString() : 'N/A'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            </div>
          </div>
        )}
        
        {/* TAB 3: SETTINGS */}
        {activeTab === 'settings' && user.role === 'admin' && (
          <div className="fade-in max-w-4xl mx-auto w-full mt-6">
            <div className="bg-white rounded-[2rem] shadow-sm border border-slate-200 p-8">
              <h2 className="text-2xl font-black text-slate-900 mb-6">System Configuration</h2>
              <div className="text-slate-500">Settings panel deployed. Admin controls for adjusting threshold sensitivities will be rendered here.</div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
