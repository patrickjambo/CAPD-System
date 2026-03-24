import re

with open("backend/python-engine/app/main.py", "r") as f:
    lines = f.readlines()

out = []
in_scan = False
for line in lines:
    if "async def scan_document(file: UploadFile = File(...), db: Session = Depends(get_db)):" in line:
        in_scan = True
        out.append(line)
        out.append("    cfg = db.query(DBConfig).first()\n")
        out.append("    max_mb = cfg.max_payload_mb if cfg else 50\n")
        out.append("    burst_trap = cfg.burstiness_trap if cfg else 9.5\n")
        continue

    if in_scan and "if len(content) > MAX_BYTES:" in line:
        out.append("    if len(content) > max_mb * 1024 * 1024:\n")
        continue

    if in_scan and "raise HTTPException(status_code=413" in line:
        out.append("        raise HTTPException(status_code=413, detail=f\"File exceeds maximum allowed size.\")\n")
        continue

    if in_scan and "sentence_results, advanced_stats = analyze_text(extracted_text)" in line:
        out.append("    sentence_results, advanced_stats = analyze_text(extracted_text, burst_trap)\n")
        continue

    out.append(line)

with open("backend/python-engine/app/main.py", "w") as f:
    f.writelines(out)
