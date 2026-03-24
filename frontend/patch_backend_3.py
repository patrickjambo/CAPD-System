import re

with open("backend/python-engine/app/main.py", "r") as f:
    content = f.read()

# Replace the async def scan_document signature properly
scan_sig = '''@app.post("/api/scan", response_model=ScanResult)
async def scan_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    cfg = db.query(DBConfig).first()
    max_mb = cfg.max_payload_mb if cfg else 50
    burst_trap = cfg.burstiness_trap if cfg else 9.5
    
    content = await file.read()
    if len(content) > max_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large")'''

# Find everything from @app.post("/api/scan"... up to `content = await file.read()` + file size check
# and replace it.
content = re.sub(r'@app\.post\("/api/scan", response_model=ScanResult\)\nasync def scan_document.*?if len\(content\) > MAX_BYTES:.*?raise HTTPException.*?MB\."\)', scan_sig, content, flags=re.DOTALL)

# Fix analyze_text call inside scan_document
content = content.replace("sentence_results, advanced_stats = analyze_text(extracted_text)", "sentence_results, advanced_stats = analyze_text(extracted_text, burst_trap)")

with open("backend/python-engine/app/main.py", "w") as f:
    f.write(content)
