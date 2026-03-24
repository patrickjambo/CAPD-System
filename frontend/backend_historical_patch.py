import re

with open("backend/python-engine/app/main.py", "r") as f:
    content = f.read()

# Make sure json is imported
if "import json" not in content:
    content = content.replace("import os", "import os\nimport json")

# Add columns to DBScanRecord
db_model_old = """    readability_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))"""
db_model_new = """    readability_score = Column(Float, default=0.0)
    sentences_json = Column(Text, nullable=True)
    stats_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))"""
content = content.replace(db_model_old, db_model_new)

# Update scan_document to save JSON
scan_save_old = """    db_record = DBScanRecord(
        filename=file.filename, safe_uid=safe_uid, ai_score=ai_score_overall, plagiarism_score=plag_score_overall,
        status=status, word_count=word_count, readability_score=advanced_stats.readability_score
    )"""
scan_save_new = """    sentences_data = [s.model_dump() for s in sentence_results]
    stats_data = advanced_stats.model_dump()
    db_record = DBScanRecord(
        filename=file.filename, safe_uid=safe_uid, ai_score=ai_score_overall, plagiarism_score=plag_score_overall,
        status=status, word_count=word_count, readability_score=advanced_stats.readability_score,
        sentences_json=json.dumps(sentences_data), stats_json=json.dumps(stats_data)
    )"""
content = content.replace(scan_save_old, scan_save_new)

# Add GET /api/reports/{id}
api_single_report = """
@app.get("/api/reports/{report_id}")
def get_report_by_id(report_id: int, db: Session = Depends(get_db)):
    r = db.query(DBScanRecord).filter(DBScanRecord.id == report_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Report not found")
        
    sentences = []
    if r.sentences_json:
        try:
            sentences = json.loads(r.sentences_json)
        except:
            pass
            
    stats = None
    if r.stats_json:
        try:
            stats = json.loads(r.stats_json)
        except:
            pass
            
    return {
        "id": r.id, "filename": r.filename, "safeUid": r.safe_uid,
        "aiScore": r.ai_score, "plagiarismScore": r.plagiarism_score,
        "status": r.status, "wordCount": r.word_count,
        "sentences": sentences, "stats": stats, "createdAt": r.created_at
    }
"""
content = content.replace("@app.post(\"/api/login\",", api_single_report + "\n@app.post(\"/api/login\",")

with open("backend/python-engine/app/main.py", "w") as f:
    f.write(content)
