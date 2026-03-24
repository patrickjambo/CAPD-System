with open("backend/python-engine/app/main.py", "r") as f:
    content = f.read()

# Replace the specific block:
bad_block = """async def scan_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    
    # Point 35: File Size Boundary Limits Setup
    if len(content) > MAX_BYTES:
        raise HTTPException(status_code=413, detail=f"File exceeds maximum allowed size of {MAX_FILE_SIZE_MB}MB.")
        
    extracted_text = extract_text_from_file(content, file.filename)
    if not extracted_text.strip():
        extracted_text = "Empty document."
        
    sentence_results, advanced_stats = analyze_text(extracted_text)"""

good_block = """async def scan_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    cfg = db.query(DBConfig).first()
    max_mb = cfg.max_payload_mb if cfg else 50
    burst_trap = cfg.burstiness_trap if cfg else 9.5
    
    content = await file.read()
    
    if len(content) > max_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large")
        
    extracted_text = extract_text_from_file(content, file.filename)
    if not extracted_text.strip():
        extracted_text = "Empty document."
        
    sentence_results, advanced_stats = analyze_text(extracted_text, burst_trap)"""

content = content.replace(bad_block, good_block)

with open("backend/python-engine/app/main.py", "w") as f:
    f.write(content)
