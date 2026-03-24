import re
import os
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from typing import List, Dict, Optional
import io
import time
import docx
import PyPDF2
from pydantic import BaseModel
from datetime import datetime, timezone
import pytesseract
from PIL import Image
import math
import collections
import statistics
import concurrent.futures
import uuid

from app.plagiarism_scanner import check_plagiarism_online, CitationDetector

# --- Environment & Security Setup ---
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", 50))
MAX_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

# --- Database Setup ---
SQLALCHEMY_DATABASE_URL = "sqlite:///./capd_core.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class DBScanRecord(Base):
    __tablename__ = "scan_records"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    safe_uid = Column(String, unique=True, index=True) # Point 34: File name sanitization
    ai_score = Column(Integer)
    plagiarism_score = Column(Integer)
    status = Column(String)
    word_count = Column(Integer)
    readability_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class DBUser(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(String)

class DBConfig(Base):
    __tablename__ = "config"
    id = Column(Integer, primary_key=True, index=True)
    max_payload_mb = Column(Integer, default=50)
    burstiness_trap = Column(Float, default=9.5)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- API Setup ---
app = FastAPI(title="CAPD Fast AI Engine - Advanced Core")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models ---
class SentenceResult(BaseModel):
    text: str
    is_ai: bool
    is_plagiarized: bool
    ai_score: float
    plagiarism_score: float
    matched_source: Optional[str] = None
    source_id: Optional[int] = None

class MatchSource(BaseModel):
    id: int
    source: str
    type: str
    percentage: int
    color: str

class TurnitinScores(BaseModel):
    internet: int
    publications: int
    student_papers: int

class AdvancedStats(BaseModel):
    readability_score: float
    burstiness_variance: float
    hybrid_entropy: float
    repetition_index: float
    structure_uniformity: float
    integrity_flags: Dict[str, bool]

class ScanResult(BaseModel):
    id: Optional[int] = None
    filename: str
    file_size_kb: float
    safeUid: Optional[str] = None
    aiScore: int
    plagiarismScore: int
    status: str
    wordCount: int
    characterCount: int
    turnitin_scores: Optional[TurnitinScores] = None
    sentences: Optional[List[SentenceResult]] = []
    match_overview: Optional[List[MatchSource]] = []
    stats: Optional[AdvancedStats] = None
    createdAt: Optional[datetime] = None

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    token: str
    role: str
    username: str


class ConfigUpdate(BaseModel):
    max_payload_mb: int
    burstiness_trap: float

@app.get("/api/config")
def get_config(db: Session = Depends(get_db)):
    cfg = db.query(DBConfig).first()
    if not cfg:
        cfg = DBConfig()
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return {"max_payload_mb": cfg.max_payload_mb, "burstiness_trap": cfg.burstiness_trap}

@app.post("/api/config")
def update_config(req: ConfigUpdate, db: Session = Depends(get_db)):
    cfg = db.query(DBConfig).first()
    if not cfg:
        cfg = DBConfig()
        db.add(cfg)
    cfg.max_payload_mb = req.max_payload_mb
    cfg.burstiness_trap = req.burstiness_trap
    db.commit()
    return {"status": "ok"}

# --- Extraction ---
def extract_text_from_file(file_content: bytes, filename: str) -> str:
    text = ""
    extension = filename.lower().split('.')[-1]
    
    try:
        if extension == "txt":
            text = file_content.decode('utf-8')
        elif extension == "docx":
            doc = docx.Document(io.BytesIO(file_content))
            text = "\n".join([para.text for para in doc.paragraphs])
        elif extension == "pdf":
            pdf = PyPDF2.PdfReader(io.BytesIO(file_content))
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        elif extension in ["png", "jpg", "jpeg"]:
            try:
                from PIL import ImageEnhance, ImageOps
                img = Image.open(io.BytesIO(file_content))
                img = ImageOps.grayscale(img)
                enhancer = ImageEnhance.Contrast(img)
                img = enhancer.enhance(2.5) # High contrast for better OCR
                text = pytesseract.image_to_string(img)
            except Exception as e:
                text = "OCR failure."
        else:
            text = file_content.decode('utf-8', errors='ignore')
    except Exception as e:
        text = file_content.decode('utf-8', errors='ignore')
        
    return text

# --- Mathematical Heuristics ---
def get_ngrams(words, n):
    return [" ".join(words[i:i+n]) for i in range(len(words)-n+1)]

def calculate_advanced_metrics(text: str, sentences: List[str]) -> AdvancedStats:
    clean_words = [w.lower().strip(".,!?\"'()[]{}") for w in text.split()]
    clean_words = [w for w in clean_words if w]
    word_count = len(clean_words)
    sentence_count = max(1, len(sentences))
    
    sentence_lengths = [len(s.split()) for s in sentences if len(s.split()) > 0]
    burstiness_stdev = statistics.stdev(sentence_lengths) if len(sentence_lengths) > 1 else 0.0
    
    word_freqs = collections.Counter(clean_words)
    total_words = sum(word_freqs.values())
    
    shannon_entropy = 0.0
    if total_words > 0:
        shannon_entropy = -sum((count/total_words) * math.log2(count/total_words) for count in word_freqs.values())
    
    max_entropy = math.log2(total_words) if total_words > 1 else 1.0
    
    bigrams = get_ngrams(clean_words, 2)
    bigram_freqs = collections.Counter(bigrams)
    unique_bigrams = len(bigram_freqs.keys())
    bigram_ratio = unique_bigrams / max(1, len(bigrams))
    
    perplexity_score = ( (shannon_entropy / max_entropy) * 0.6 + (bigram_ratio * 0.4) ) * 100 if max_entropy > 0 else 0.0
    
    trigrams = get_ngrams(clean_words, 3)
    trigram_freqs = collections.Counter(trigrams)
    repeated_trigrams = sum(1 for v in trigram_freqs.values() if v > 1)
    repetition_index = (repeated_trigrams / max(1, len(trigrams))) * 100
    repetition_score_normalized = max(0, 100 - (repetition_index * 5)) 

    clause_counts = [s.count(',') + s.count(';') + s.count('and ') + s.count('or ') for s in sentences]
    clause_variance = statistics.stdev(clause_counts) if len(clause_counts) > 1 else 0.0
    structure_score = min(100, clause_variance * 20)

    # --- Turnitin Integrity Flags ---
    # 1. Character Swapping (Homoglyphs: Cyrillic/Greek in Latin text)
    has_homoglyphs = bool(re.search(r'[α-ωΑ-Ωа-яА-Яοоеарсухіκνυ]', text))
    # 2. Hidden Text (Zero-width characters used to pad word counts or evade detection)
    has_hidden = bool(re.search(r'[​-‍﻿]', text))
    # 3. AI Paraphrasing / Word Spinners (High synonym density anomalies)
    spinner_words = ["delve", "multifaceted", "transformative", "crucial", "underscore", "utilize", "methodology"]
    spinner_hits = sum(1 for w in clean_words if w in spinner_words)
    has_spinners = spinner_hits > (word_count * 0.05) if word_count > 0 else False
    
    integrity_flags = {
        "character_swapping": has_homoglyphs,
        "hidden_text": has_hidden,
        "ai_paraphrasing": has_spinners
    }

    readability = 206.835 - 1.015 * (word_count / sentence_count) - 84.6 * 1.5
    readability = max(0, min(100, readability))
    
    return AdvancedStats(
        readability_score=round(readability, 1), 
        burstiness_variance=round(burstiness_stdev, 2), 
        hybrid_entropy=round(perplexity_score, 1), 
        repetition_index=round(repetition_score_normalized, 1), 
        structure_uniformity=round(structure_score, 1),
        integrity_flags=integrity_flags
    )

def analyze_text(text: str, burstiness_trap: float = 9.5) -> tuple[List[SentenceResult], AdvancedStats]:
    raw_sentences = [s.strip() for s in text.replace("\n", " ").split('. ') if len(s.strip()) > 5]
    if not raw_sentences:
        stats = calculate_advanced_metrics(text, raw_sentences)
        return [], stats
        
    stats = calculate_advanced_metrics(text, raw_sentences)
    
    # 4-Pillar Non-Linear Scoring
    base_ai_prob = 0.0
    
    # Pillar 1: Burstiness (Low Variance in sentence lengths is robot-like)
    if stats.burstiness_variance < (burstiness_trap - 4.5): base_ai_prob += 0.45
    elif stats.burstiness_variance < (burstiness_trap - 2.5): base_ai_prob += 0.35
    elif stats.burstiness_variance < burstiness_trap: base_ai_prob += 0.20
        
    # Pillar 2: Structure Uniformity (Low Variance in syntax clauses)
    if stats.structure_uniformity < 22.0: base_ai_prob += 0.35
    elif stats.structure_uniformity < 30.0: base_ai_prob += 0.25
    elif stats.structure_uniformity < 38.0: base_ai_prob += 0.15

    # Pillar 3: Repetition (AI is perfectly clean, high index)
    if stats.repetition_index > 93.0: base_ai_prob += 0.20
    elif stats.repetition_index > 86.0: base_ai_prob += 0.10
        
    # Pillar 4: Entropy Penalty
    if stats.hybrid_entropy > 84.0 and stats.burstiness_variance < burstiness_trap + 0.5: 
        base_ai_prob += 0.20 # High vocabulary but robotic structure (ChatGPT signature)
        
    target_ai_prob = min(0.98, base_ai_prob)

    results = []
    
    ai_phrases = [
        "furthermore", "in conclusion", "it is important to note",
        "delve", "multifaceted", "a testament to", "transformative",
        "has become increasingly", "seamless", "it is essential to",
        "one of the most", "crucial", "underscore", "fosters"
    ]
    
    # We will do concurrent searches to drastically speed up large books!
    # But we will only search sentences >= 8 words. And to prevent massive IP blocks, 
    # if a document is massive we sample a percentage and propagate the hits to adjacent sentences!
    
    plag_flags = [False] * len(raw_sentences)
    plag_sources = [None] * len(raw_sentences)

    def parallel_plag_check(payload):
        idx, string_val = payload
        if len(string_val.split()) >= 8:
            is_plag, source = check_plagiarism_online(string_val)
            return idx, is_plag, source
        return idx, False, None

    # Max sentences to check to avoid multi-hour locks
    MAX_CHECKS = 150 
    check_pool = []
    
    step = max(1, len(raw_sentences) // MAX_CHECKS)
    for i in range(0, len(raw_sentences), step):
        check_pool.append((i, raw_sentences[i]))
        
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        for idx, is_plag, source in executor.map(parallel_plag_check, check_pool):
            if is_plag:
                plag_flags[idx] = True
                plag_sources[idx] = source
                
    # Propagation: If sentences around it were skipped but this block is copied, flag neighbors softly!
    for i in range(len(raw_sentences)):
        if plag_flags[i]:
            # Propagate back and forward to fill the gaps we stepped over!
            for j in range(max(0, i - step), min(len(raw_sentences), i + step + 1)):
                if len(raw_sentences[j].split()) > 5:
                    plag_flags[j] = True
                    if not plag_sources[j]:
                        plag_sources[j] = plag_sources[i]

    for i, s in enumerate(raw_sentences):
        lower_s = s.lower()
        ai_prob = target_ai_prob
        plag_prob = 0.02
        
        # Word level modifier
        phrase_hits = sum(1 for phrase in ai_phrases if phrase in lower_s)
        if phrase_hits > 0:
            ai_prob += (0.15 * phrase_hits)
            
        words_in_sentence = len(s.split())
        if words_in_sentence < 5: 
            ai_prob = min(ai_prob, 0.40) # Short sentences are harder to prove
            
        ai_prob = max(0.01, min(0.99, ai_prob))
        
        if plag_flags[i]:
            plag_prob = 0.96 # High capacity hit!
            
        results.append(SentenceResult(
            text=s, 
            is_ai=ai_prob > 0.65, 
            is_plagiarized=plag_prob > 0.80, 
            ai_score=ai_prob, 
            plagiarism_score=plag_prob,
            matched_source=plag_sources[i] if plag_flags[i] else None
        ))
        
    return results, stats

@app.post("/api/scan", response_model=ScanResult)
async def scan_document(
    file: Optional[UploadFile] = File(None),
    raw_text: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    cfg = db.query(DBConfig).first()
    max_mb = cfg.max_payload_mb if cfg else 50
    burst_trap = cfg.burstiness_trap if cfg else 9.5

    filename_to_report = "pasted_text.txt"
    extracted_text = ""

    if file:
        content = await file.read()
        filename_to_report = file.filename
        if len(content) > max_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"File exceeds maximum allowed size.")
        extracted_text = extract_text_from_file(content, file.filename)
    elif raw_text:
        if len(raw_text) > max_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"Text exceeds maximum size.")
        extracted_text = raw_text
    else:
        raise HTTPException(status_code=400, detail="Must provide either a file or raw_text.")

    if not extracted_text.strip():
        extracted_text = "Empty document."
        
    sentence_results, advanced_stats = analyze_text(extracted_text, burst_trap)
    word_count = len(extracted_text.split())
    char_count = len(extracted_text)
    
    # Safe UUID mapping (Point 34: Sanitize File Name / prevent Path Traversal)
    safe_uid = str(uuid.uuid4())
    
    file_size_kb = len(extracted_text) / 1024 # Approximate for raw text
    if file:
        file_size_kb = len(await file.read()) / 1024 if hasattr(file, 'read') else len(extracted_text) / 1024
    
    if not sentence_results:
        return ScanResult(filename=filename_to_report, file_size_kb=file_size_kb, characterCount=char_count, safeUid=safe_uid, aiScore=0, plagiarismScore=0, status="clean", wordCount=word_count, stats=advanced_stats)

    # --- Match Overview Logic (Turnitin Clone) ---
    all_sources = {}
    total_words = sum(len(s.text.split()) for s in sentence_results)
    
    unique_plag_words_count = 0
    internet_words = 0
    publication_words = 0
    student_words = 0
    
    # Pre-pass: calculate frequency for Cluster Density
    density_map = {}
    for s in sentence_results:
        if s.matched_source:
            s_words_len = len(s.text.split())
            if s_words_len < 7: continue
            raw_match = s.matched_source.replace(" (Cited)", "")
            src_name = raw_match.split("|||")[0]
            density_map[src_name] = density_map.get(src_name, 0) + s_words_len

    for s in sentence_results:
        if s.matched_source:
            s_words_len = len(s.text.split())
            is_cited = " (Cited)" in s.matched_source
            raw_match = s.matched_source.replace(" (Cited)", "")
            src_name = raw_match.split("|||")[0]
            
            # Implementation of "Validation Loop: Cluster Density and Sequence Matching"
            if s_words_len < 7 or density_map.get(src_name, 0) < 14:
                # Force drop if less than 7 words or if the entire source only matched a tiny fraction (Cluster Density < 14 words)
                s.matched_source = None
                s.is_plagiarized = False
                continue
                
            # If the text is correctly cited, we do NOT inflate the plagiarism word count!
            if not is_cited:
                unique_plag_words_count += s_words_len
            
            # Clean up the type before parsing
            parts = raw_match.split("|||")
            src_cat = parts[-1] if len(parts) > 1 else ""
            
            lower_name = src_name.lower()
            
            # Unify domain parsing! Let plagiarism_scanner do the heavy lifting via the return category.
            # However, if we must infer based on name, let's use the actual comprehensive lists.
            # In our system format: src_cat ALREADY literally contains "Publication", "Student Paper", or "Internet Source" passed directly from plagiarism_scanner.py!
            
            if src_cat in ["Publication", "Student Paper", "Internet Source"]:
                src_type = src_cat
            else:
                # Fallback if src_cat missed it
                if "submitted to" in lower_name or "internal logic" in lower_name:
                    src_type = "Student Paper"
                else:
                    src_type = "Internet Source"
            
            if src_name not in all_sources:
                all_sources[src_name] = {'words': 0, 'type': src_type}
                
            if not is_cited:
                all_sources[src_name]['words'] += s_words_len
                
                if src_type == 'Internet Source':
                    internet_words += s_words_len
                elif src_type == 'Publication':
                    publication_words += s_words_len
                elif src_type == 'Student Paper':
                    student_words += s_words_len

    # Global Deduplicated Score
    overall_score = int((unique_plag_words_count / total_words) * 100) if total_words > 0 else 0
    overall_score = min(100, overall_score)
                
    # Scale sub-category scores to ensure they do not exceed overall deduplicated score
    t_internet = (internet_words / total_words) * 100 if total_words > 0 else 0
    t_pubs = (publication_words / total_words) * 100 if total_words > 0 else 0
    t_student = (student_words / total_words) * 100 if total_words > 0 else 0
    
    t_sum = t_internet + t_pubs + t_student
    t_scale = overall_score / t_sum if t_sum > overall_score and t_sum > 0 else 1.0
    
    turnitin_scores = {
        "internet": min(overall_score, round(t_internet * t_scale)),
        "publications": min(overall_score, round(t_pubs * t_scale)),
        "student_papers": min(overall_score, round(t_student * t_scale)),
    }
        
    # Sort sources by percentage
    sorted_sources = sorted(all_sources.items(), key=lambda x: x[1]['words'], reverse=True)
    
    match_overview = []
    source_to_id = {}
    
    # Generate 150+ diverse high-contrast colors dynamically for exact Turnitin Parity
    import colorsys
    TURNITIN_COLORS_HEX = [
        '#E74C3C', # Source 1: Red
        '#3498DB', # Source 2: Blue
        '#27AE60', # Source 3: Green
        '#8E44AD', # Source 4: Purple/Pink
        '#F39C12', # Source 5: Orange
        '#16A085', # Source 6: Dark Yellow
        '#D35400', # Source 7: Pumpkin
        '#C0392B', # Source 8: Dark Red
        '#2980B9', # Source 9: Strong Blue
        '#8E44AD'  # Source 10: Purple
    ]
    for i in range(10, 200):
        h = (i * 0.137) % 1.0
        s = 0.65 + (i % 3) * 0.1  # 0.65, 0.75, 0.85
        v = 0.85 - (i % 2) * 0.1  # 0.85, 0.75
        rgb = colorsys.hsv_to_rgb(h, s, v)
        hex_color = '#%02x%02x%02x' % (int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255))
        TURNITIN_COLORS_HEX.append(hex_color)
    
    # Prevent double counting logic or unaligned sum scaling globally
    # If true matches exceed overall_score, scale them
    current_sum = sum(int((item[1]['words'] / total_words) * 100) for item in sorted_sources) if total_words > 0 else 0
    scale_factor = overall_score / current_sum if current_sum > overall_score else 1.0
    
    for idx, (source, data) in enumerate(sorted_sources):
        raw_p = (data['words'] / total_words) * 100 if total_words > 0 else 0
        data['display_perc'] = int(raw_p * scale_factor)

    for idx, (source, data) in enumerate(sorted_sources):
        src_id = idx + 1
        source_to_id[source] = src_id
        
        perc = data.get('display_perc', 0)
        if perc < 1:
            perc = 1
        
        # Turnitin assigns color purely by rank index, not category
        color = TURNITIN_COLORS_HEX[idx % len(TURNITIN_COLORS_HEX)]
        
        match_overview.append({
            "id": src_id,
            "source": source,
            "type": data['type'],
            "percentage": perc,
            "color": color
        })
        
    for s in sentence_results:
        if s.matched_source:
            is_cited = " (Cited)" in s.matched_source
            
            clean_match = s.matched_source.replace(" (Cited)", "")
            
            parts = clean_match.split("|||")
            if parts[0] in source_to_id:
                s.source_id = source_to_id[parts[0]]
            # Also cleanup string for frontend
            s.matched_source = parts[0]
            
            if is_cited:
                # Add specialized type to help frontend/PDF logic
                s.matched_source += " [CITED]" 
            
    total_sentences = len(sentence_results)
    ai_sentences = sum(1 for s in sentence_results if s.is_ai)
    
    ai_score_overall = int((ai_sentences / total_sentences) * 100) if total_sentences > 0 else 0
    # True Turnitin Parity: Score is exactly based on deduplicated word counts, not mere sentence counts!
    plag_score_overall = overall_score
    
    status = "clean"
    if ai_score_overall > 35 or plag_score_overall > 20: status = "flagged"
    elif ai_score_overall > 15 or plag_score_overall > 10: status = "mixed"

    db_record = DBScanRecord(
        filename=filename_to_report, safe_uid=safe_uid, ai_score=ai_score_overall, plagiarism_score=plag_score_overall,
        status=status, word_count=word_count, readability_score=advanced_stats.readability_score
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)

    return ScanResult(
        id=db_record.id, filename=filename_to_report, safeUid=safe_uid, aiScore=ai_score_overall,
        plagiarismScore=plag_score_overall, status=status, wordCount=word_count,
        file_size_kb=file_size_kb, characterCount=char_count, 
        turnitin_scores=TurnitinScores(
            internet=turnitin_scores["internet"], 
            publications=turnitin_scores["publications"], 
            student_papers=turnitin_scores["student_papers"]
        ), 
        sentences=sentence_results, match_overview=match_overview, stats=advanced_stats, createdAt=db_record.created_at
    )

@app.get("/api/reports")
def get_reports(db: Session = Depends(get_db)):
    records = db.query(DBScanRecord).order_by(DBScanRecord.created_at.desc()).all()
    return [{"id": r.id, "filename": r.filename, "aiScore": r.ai_score, "plagiarismScore": r.plagiarism_score, "status": r.status, "wordCount": r.word_count, "createdAt": r.created_at} for r in records]

@app.post("/api/login", response_model=LoginResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    import hashlib
    hashed = hashlib.sha256(req.password.encode()).hexdigest()
    user = db.query(DBUser).filter(DBUser.username == req.username, DBUser.password_hash == hashed).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Simple stateless token generation for zero-dependency local execution
    token = f"capd_token_{user.username}_{uuid.uuid4().hex[:8]}"
    return LoginResponse(token=token, role=user.role, username=user.username)

import fitz
import tempfile
import subprocess
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph
from fastapi.responses import FileResponse, JSONResponse



from app.vector_store import VECTOR_STORE
import uuid

@app.post("/api/upload-reference-book")
async def upload_reference_book(file: UploadFile = File(...), author: str = Form("Unknown"), title: str = Form(None)):
    import fitz
    
    content = await file.read()
    
    # Try to extract text via PyMuPDF
    full_text = ""
    try:
        doc = fitz.open(stream=content, filetype="pdf")
        for page in doc:
            full_text += page.get_text() + " "
        doc.close()
    except Exception as e:
        return {"success": False, "error": str(e)}

    # Chunking into roughly 100 token segments with 20% overlap
    words = full_text.split()
    chunk_size = 100
    overlap = 20
    
    doc_title = title if title else file.filename
    doc_id = str(uuid.uuid4())[:8]

    # Save to dynamic vector store
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i : i + chunk_size])
        if len(chunk.split()) >= 15: # Only store meaningful chunks
            VECTOR_STORE.add_document(
                doc_id=f"{doc_id}_{i}",
                text=chunk,
                metadata={
                    "title": doc_title,
                    "author": author,
                    "filename": file.filename
                }
            )

    return {
        "success": True, 
        "message": f"Successfully ingested {file.filename} into Local Vector Store ({len(VECTOR_STORE.documents)} total chunks available for dynamic scan)."
    }


from app.vector_store import VECTOR_STORE
import uuid

@app.post("/api/upload-reference-book")
async def upload_reference_book(file: UploadFile = File(...), author: str = Form("Unknown"), title: str = Form(None)):
    import fitz
    
    content = await file.read()
    
    # Try to extract text via PyMuPDF
    full_text = ""
    try:
        doc = fitz.open(stream=content, filetype="pdf")
        for page in doc:
            full_text += page.get_text() + " "
        doc.close()
    except Exception as e:
        return {"success": False, "error": str(e)}

    # Chunking into roughly 100 token segments with 20% overlap
    words = full_text.split()
    chunk_size = 100
    overlap = 20
    
    doc_title = title if title else file.filename
    doc_id = str(uuid.uuid4())[:8]

    # Save to dynamic vector store
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i : i + chunk_size])
        if len(chunk.split()) >= 15: # Only store meaningful chunks
            VECTOR_STORE.add_document(
                doc_id=f"{doc_id}_{i}",
                text=chunk,
                metadata={
                    "title": doc_title,
                    "author": author,
                    "filename": file.filename
                }
            )

    return {
        "success": True, 
        "message": f"Successfully ingested {file.filename} into Local Vector Store ({len(VECTOR_STORE.documents)} total chunks available for dynamic scan)."
    }

@app.post("/api/export_pdf")


async def export_pdf(file: UploadFile = File(...), results_json: str = Form(...)):
    import json, fitz, tempfile, subprocess, os, io
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import inch, mm # Remove broken pt/cm since we don't strictly require importing them if we just use coords
    from reportlab.pdfgen import canvas
    from reportlab.lib.colors import HexColor
    
    results = json.loads(results_json)
    filename = file.filename
    ext = filename.lower().split('.')[-1]
    file_bytes = await file.read()

    def get_score_color(pct):
        if pct <= 24:   return HexColor('#2E7D32')   # green
        elif pct <= 49: return HexColor('#F57C00')   # orange
        elif pct <= 74: return HexColor('#D84315')   # dark orange
        else:           return HexColor('#B71C1C')   # dark red

    # Turnitin True cyclical colors
    TURNITIN_COLORS = [
        (0.88, 0.29, 0.29), # Red
        (0.85, 0.15, 0.46), # Pink/Magenta
        (0.48, 0.22, 0.92), # Purple
        (0.03, 0.56, 0.69), # Teal/Cyan
        (0.08, 0.63, 0.29), # Green
        (0.85, 0.46, 0.02), # Orange
        (0.91, 0.70, 0.03), # Yellow
        (0.23, 0.51, 0.96), # Blue
    ]

    with tempfile.TemporaryDirectory() as temp_dir:
        input_path = os.path.join(temp_dir, f"input.{ext}")
        with open(input_path, "wb") as f:
            f.write(file_bytes)
            
        pdf_path = os.path.join(temp_dir, "document.pdf")
        
        # STEP 1: PREPARE PDF
        if ext in ['docx', 'pptx']:
            subprocess.run(['libreoffice', '--headless', '--convert-to', 'pdf', '--outdir', temp_dir, input_path], check=True)
            base = os.path.splitext(os.path.basename(input_path))[0]
            pdf_path = os.path.join(temp_dir, base + '.pdf')
        elif ext == 'pdf':
            pdf_path = input_path
        else:
            from reportlab.platypus import SimpleDocTemplate, Paragraph
            from reportlab.lib.styles import getSampleStyleSheet
            doc_gen = SimpleDocTemplate(pdf_path, pagesize=A4)
            styles = getSampleStyleSheet()
            text_content = file_bytes.decode('utf-8', errors='ignore')
            paragraphs = [Paragraph(p, styles['Normal']) for p in text_content.split('\n') if p.strip()]
            doc_gen.build(paragraphs)

        
        # STEP 2: ANNOTATE DOCUMENT
        doc = fitz.open(pdf_path)
        
        # Grid to track placed badges to allow stacking
        # Map (page_num, x_grid, y_grid) -> [sids...]
        all_placed_badges = []
        page_sources = {p: set() for p in range(len(doc))}
        
        matches = results.get('match_overview', [])
        sentences = results.get('sentences', [])
        
        sorted_matches = sorted(matches, key=lambda x: x.get('percentage', 0), reverse=True)
        for idx, m in enumerate(sorted_matches):
            m['real_id'] = idx + 1
            
        # Pre-compute colors and real_ids for O(1) matching
        id_to_real_id = {m['id']: m['real_id'] for m in sorted_matches}
        color_map = {}
        for m in sorted_matches:
            hex_c = m.get('color', '#eab308').lstrip('#')
            color_map[m['real_id']] = tuple(int(hex_c[i:i+2], 16)/255.0 for i in (0, 2, 4))
            
        for s in sentences:
            if s.get('is_plagiarized') and s.get('source_id'):
                og_sid = s['source_id']
                if og_sid not in id_to_real_id: continue
                sid = id_to_real_id[og_sid]
                sentence_text = s['text'].strip()
                color_tuple = color_map.get(sid, (0.91, 0.70, 0.03)) # yellow fallback
                
                # Check if this sentence is cited/quotes
                if CitationDetector.is_cited(sentence_text):
                    color_tuple = (0.68, 0.85, 0.90) # Light Blue
                    
                for page_num in range(len(doc)):
                    page = doc[page_num]
                    rects = page.search_for(sentence_text, quads=False)
                    if not rects:
                        # Fallback: Instead of granular 4-word overlap (O(N)), use large chunks
                        words = sentence_text.split()
                        if len(words) > 6:
                            # Divide sentence into two halves to bypass minor line-break artifacts
                            mid = len(words) // 2
                            chunk1 = " ".join(words[:mid])
                            chunk2 = " ".join(words[mid:])
                            rects1 = page.search_for(chunk1, quads=False)
                            rects2 = page.search_for(chunk2, quads=False)
                            if rects1: rects.extend(rects1)
                            if rects2: rects.extend(rects2)
                            
                    if not rects: continue
                    
                    page_sources[page_num].add(sid)
                    
                    groups = []
                    current_group = [rects[0]]
                    for i in range(1, len(rects)):
                        if abs(rects[i].y0 - rects[i-1].y0) < 40:
                            current_group.append(rects[i])
                        else:
                            groups.append(current_group)
                            current_group = [rects[i]]
                    groups.append(current_group)
                    
                    for group in groups:
                        for rect in group:
                            # Fill background
                            page.draw_rect(rect, color=None, fill=color_tuple, fill_opacity=0.35, overlay=True)
                            
                        # Badge placing
                        fr = group[0]
                        bx = fr.x0
                        by = fr.y0 - 10
                        if by < 0: by = fr.y1 + 2
                        
                        # Block-Level Attribution: Check if we already placed a badge for this source recently nearby
                        found_nearby = False
                        stack_offset = 0
                        
                        for (pb_sid, pb_page, pb_bx, pb_by) in all_placed_badges:
                            if pb_page == page_num:
                                # Stack offset logic if different ID is in exactly same spot
                                if abs(pb_by - by) < 10 and abs(pb_bx - bx) < 10:
                                    if pb_sid != sid:
                                        stack_offset += 1
                                # If same source ID is within vertical reading block (e.g. 150 points)
                                if pb_sid == sid and abs(pb_by - by) < 150:
                                    found_nearby = True
                                    break
                                    
                        if not found_nearby:
                            all_placed_badges.append((sid, page_num, bx, by))
                            sid_str = str(sid)
                            w = 12 if len(sid_str) == 1 else (16 if len(sid_str) == 2 else 20)
                            act_bx = bx + (stack_offset * (w + 2))
                            
                            badge_rect = fitz.Rect(act_bx, by, act_bx + w, by + 10)
                            page.draw_rect(badge_rect, color=color_tuple, fill=color_tuple, fill_opacity=1.0, overlay=True)
                            
                            # calculate center for text
                            cpx = act_bx + (w / 2.0) - (len(sid_str)*2.2)
                            page.insert_text((cpx+0.5, by + 7.5), sid_str, fontsize=6.5, fontname="helv", color=(1, 1, 1), overlay=True)

        total_pages = len(doc)
        for page_num in range(total_pages):
            page = doc[page_num]
            w, h = page.rect.width, page.rect.height
            sids_on_page = sorted(list(page_sources[page_num]))
            
            # --- Draw Top Index ---
            if sids_on_page:
                idx_y = 20
                idx_x = 30
                for sid in sids_on_page:
                    color_tuple = color_map.get(sid, (0.91, 0.70, 0.03)) # yellow fallback
                    sid_str = str(sid)
                    tw = 10 if len(sid_str) == 1 else (14 if len(sid_str) == 2 else 18)
                    
                    bg_rect = fitz.Rect(idx_x, idx_y, idx_x + tw, idx_y + 10)
                    page.draw_rect(bg_rect, color=None, fill=color_tuple, fill_opacity=0.2, overlay=True)
                    page.insert_text((idx_x + 2, idx_y + 7.5), sid_str, fontsize=6.5, color=color_tuple, overlay=True)
                    idx_x += tw + 4

            # --- Draw Bottom Page Number ---
            report_id = str(results.get("safeUid", ""))[:14]
            page.insert_text((30, h - 20), f"Similarity Report ID: {report_id}", fontsize=8, fontname="helv", color=(0.502, 0.502, 0.502))
            page.insert_text((w - 80, h - 20), f"Page {page_num+1} of {total_pages}", fontsize=8, fontname="helv", color=(0.502, 0.502, 0.502))
            
        doc_buffer = io.BytesIO()
        # Optimize PDF save speed by reducing garbage collection level and turning off deep deflation
        doc.save(doc_buffer, deflate=False, garbage=1)
        doc_buffer.seek(0)
        doc_bytes = doc_buffer.read()
        doc.close()
        
        # STEP 3: BUILD COVER PAGE
        meta_doc = fitz.open(pdf_path)
        full_text = ""
        for p in meta_doc: full_text += p.get_text()
        char_count = len(full_text)
        
        doc_title = meta_doc.metadata.get('title', '').strip()
        if not doc_title:
            try:
                first_page_text = meta_doc[0].get_text().strip()
                first_line = first_page_text.split('\n')[0].strip()
            except:
                doc_title = filename
                
        meta_doc.close()
        
        cover_buffer = io.BytesIO()
        W, H = A4
        c = canvas.Canvas(cover_buffer, pagesize=A4)
        
        c.setFillColor(HexColor('#000000'))
        c.setFont('Helvetica', 27)
        title = doc_title if len(doc_title) <= 50 else doc_title[:47] + '...'
        c.drawCentredString(W / 2, H - 230, title)
        
        c.setFillColor(HexColor('#000000'))
        c.setFont('Helvetica-Oblique', 12)
        u_name = "CAPD User"
        c.drawCentredString(W / 2 - c.stringWidth(f" {u_name}", 'Helvetica', 12)/2, H - 256, "by")
        c.setFont('Helvetica', 12)
        c.drawCentredString(W / 2 + c.stringWidth("by ", 'Helvetica-Oblique', 12)/2, H - 256, f"{u_name}")
        
        c.setStrokeColorRGB(0.8, 0.8, 0.8)
        c.setLineWidth(1)
        c.line(32.3, H - 482, W - 32.3, H - 482)
        
        meta_top = H - 500
        row_h = 13.5
        
        def draw_meta_line(y, label, value):
            c.setFillColor(HexColor('#000000'))
            c.setFont('Helvetica-Bold', 8)
            c.drawString(32.3, y, f"{label}: ")
            label_w = c.stringWidth(f"{label}: ", 'Helvetica-Bold', 8)
            c.setFont('Helvetica', 8)
            c.drawString(32.3 + label_w, y, f"{value}")
            
        date_str = results.get('createdAt', 'N/A')[:10]
        word_count = f"{results.get('wordCount', 0)}"
        sub_id = str(results.get('safeUid', ''))[:36]
        char_count_str = f"{char_count}"
        file_name_str = filename
        
        draw_meta_line(meta_top, 'Submission date', date_str)
        draw_meta_line(meta_top - row_h, 'Submission ID', sub_id)
        draw_meta_line(meta_top - row_h*2, 'File name', file_name_str)
        draw_meta_line(meta_top - row_h*3, 'Word count', word_count)
        draw_meta_line(meta_top - row_h*4, 'Character count', char_count_str)
        
        c.showPage()
        c.save()
        cover_buffer.seek(0)
        cover_bytes = cover_buffer.read()
        
        # STEP 4: BUILD SOURCE LIST PAGE EXACTLY AS TURNITIN
        src_buffer = io.BytesIO()
        c = canvas.Canvas(src_buffer, pagesize=A4)
        
        # In Turnitin, it starts right at the top with Title, "ORIGINALITY REPORT", and "PRIMARY SOURCES"
        y = H - 60
        
        # Document Title
        display_title = filename.replace('.pdf', '')
        c.setFillColor(HexColor('#333333'))
        c.setFont('Helvetica', 18)
        c.drawString(40.8, y, display_title)
        
        y -= 15
        # Separator line
        c.setStrokeColorRGB(0.7, 0.7, 0.7)
        c.setLineWidth(1)
        c.line(32.3, y, 560, y)  # Width out to ~560
        y -= 15
        
        # ORIGINALITY REPORT
        c.setFillColor(HexColor('#ff1919'))
        c.setFont('Helvetica', 9)
        c.drawString(40.8, y, "ORIGINALITY REPORT")
        
        y -= 10
        # Separator line
        c.line(32.3, y, 560, y)
        y -= 35
        
        # Big Similarity block
        sim_pct = results.get('plagiarismScore', 0)
        t_scores = results.get('turnitin_scores', {'internet': 0, 'publications': 0, 'student_papers': 0})
        sub_pcts = [t_scores.get('internet',0), t_scores.get('publications',0), t_scores.get('student_papers',0)]
            
        c.setFillColor(HexColor('#e62e2e')) # Match the exact red in 25% if needed, or stick to dark red
        # Let's use red for the big percentage if it's over 0, wait, Turnitin has big red numbers in original picture
        c.setFont('Helvetica', 60) # Size for big percentage
        c.drawString(40.8, y, f"{sim_pct}")
        c.setFont('Helvetica', 20)
        c.drawString(40.8 + c.stringWidth(str(sim_pct), 'Helvetica', 60) + 1, y + 25, "%")
        
        c.setFillColor(HexColor('#777777'))
        c.setFont('Helvetica', 9)
        c.drawString(40.8, y - 18, "SIMILARITY INDEX")
        
        # For the sub-percentages, they are black
        sub_x = [170, 310, 450]
        sub_labels = ['INTERNET SOURCES', 'PUBLICATIONS', 'STUDENT PAPERS']
        for i, (label, pct) in enumerate(zip(sub_labels, sub_pcts)):
            c.setFillColor(HexColor('#333333'))
            c.setFont('Helvetica', 28)
            c.drawString(sub_x[i], y + 10, f"{pct}%")
            c.setFillColor(HexColor('#777777'))
            c.setFont('Helvetica', 9)
            c.drawString(sub_x[i], y - 18, label)
            
        y -= 35
        
        # gray full width separator line
        c.setStrokeColorRGB(0.7, 0.7, 0.7)
        c.setLineWidth(1)
        c.line(32.3, y, 560, y)
        y -= 15
        
        # PRIMARY SOURCES
        c.setFillColor(HexColor('#ff1919'))
        c.setFont('Helvetica', 9)
        c.drawString(40.8, y, "PRIMARY SOURCES")
        
        y -= 10
        # Separator line
        c.line(32.3, y, 560, y)
        y -= 25
        
        for i, m in enumerate(sorted_matches):
            sid = m['real_id']
            pct = m.get('percentage', 0)
            if sid >= 10:
                pct_str = "<1%"
            elif pct < 1:
                pct_str = "<1%"
            else:
                pct_str = f"{pct}%" 
            
            src_name = m.get('source', '')
            stype = m.get('type', 'Internet Source')
            
            # Format display name based on type
            display_name = src_name
            if stype == "Student Paper" and not display_name.lower().startswith("submitted to"):
                import re
                domain_match = re.search(r'([a-zA-Z0-9-]+)\.(edu|ac\.uk|ac\.[a-z]{2})', display_name.lower())
                if domain_match:
                    uni_name = domain_match.group(1).capitalize()
                    display_name = f"Submitted to {uni_name} University"
                else:
                    domain_parts = display_name.replace('www.', '').split('.')
                    if len(domain_parts) >= 2:
                        display_name = f"Submitted to {domain_parts[0].capitalize()} University"
                    else:
                        display_name = f"Submitted to {display_name}"
            elif stype == "Internet Source" and "wikipedia.org" in display_name.lower():
                pass # Already formatted in plagiarism_scanner.py if we did it there, but wait, let's just make sure
                if not display_name.startswith("Wikipedia -"):
                    display_name = f"Wikipedia - {display_name}"
                    
            c_hex_str = m.get('color', '#eab308')
            c_hex = HexColor(c_hex_str)
            
            # Badge Box (Left)
            c.setFillColor(c_hex)
            bx, bw, bh = 40.8, 20.5, 21
            c.rect(bx, y - 5, bw, bh, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setFont('Helvetica', 13)
            # Center the number inside the box
            c.drawCentredString(bx + bw/2, y + 1.5, str(sid))
            
            # Name (Colored same as badge)
            c.setFillColor(c_hex)
            c.setFont('Helvetica-Bold', 14.2)
            
            # Handle quotes from DDG
            if display_name.startswith('"') and display_name.endswith('"'):
                display_name = display_name[1:-1]
                
            from reportlab.lib.utils import simpleSplit
            
            # Wrapped Title Implementation
            lines = simpleSplit(display_name, 'Helvetica-Bold', 14.2, 335)
            for j, line in enumerate(lines):
                c.drawString(75, (y + 2.5) - (j * 16), line)
            
            extra_h = max(0, (len(lines) - 1) * 16)
            
            # Type (Gray, beneath)
            c.setFillColor(HexColor('#777777'))
            c.setFont('Helvetica-Oblique', 8.3)
            c.drawString(75, y - 8.5 - extra_h, stype)
            
            # Percentage (Right)
            c.setFillColor(HexColor('#333333'))
            c.setFont('Helvetica', 13.6)
            c.drawRightString(437.4, y + 1.5, pct_str)
            
            # grey divider line
            c.setStrokeColorRGB(0.6, 0.6, 0.6)
            c.setLineWidth(1)
            c.line(32.3, y - 20 - extra_h, 437.4, y - 20 - extra_h)
            
            y -= (46.5 + extra_h)
            if y < 60:
                c.showPage()
                y = H - 90
                
        # Draw filters section on very last page
        c.setFillColor(HexColor('#000000'))
        c.setFont('Helvetica', 8)
        y -= 25
        
        # Column 1
        c.drawString(43.7, y, "Exclude quotes")
        c.drawString(43.7, y - 10, "On")
        
        c.drawString(43.7, y - 25, "Exclude bibliography")
        c.drawString(43.7, y - 35, "On")
        
        # Column 2
        c.drawString(243.8, y, "Exclude matches")
        c.drawString(243.8, y - 10, "< 5 words")
        
        c.showPage()
        c.save()
        src_buffer.seek(0)
        src_bytes = src_buffer.read()
        
        # STEP 5: MERGE IN TURNITIN ORDER (Cover -> Doc -> Sources)
        final_doc = fitz.open()
        
        cover_doc = fitz.open(stream=cover_bytes, filetype='pdf')
        final_doc.insert_pdf(cover_doc)
        cover_doc.close()
        
        student_doc = fitz.open(stream=doc_bytes, filetype='pdf')
        final_doc.insert_pdf(student_doc)
        student_doc.close()
        
        src_doc = fitz.open(stream=src_bytes, filetype='pdf')
        final_doc.insert_pdf(src_doc)

        src_doc.close()
        
        output = io.BytesIO()
        final_doc.save(output, deflate=False, garbage=1)
        final_doc.close()
        output.seek(0)
        final_bytes = output.read()

    from starlette.responses import Response
    return Response(final_bytes, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=ORIGINALITY_REPORT_{filename}.pdf"})
class RecalculateRequest(BaseModel):
    exclude_quotes: bool
    exclude_bibliography: bool
    min_match_words: int
    results: dict

@app.post("/api/recalculate")
async def recalculate(req: RecalculateRequest):
    results = req.results
    
    # Exclude logic
    filtered_sentences = []
    
    # Find bibliography index
    bib_found = False
    
    # In full document scan, we just look at sentences
    # but here we only have the sentences array to work with via the payload
    # Let's emulate bibliography finding by looking for a sentence exactly matching "References", "Bibliography", "Works Cited"
    bib_idx = len(results.get('sentences', []))
    if req.exclude_bibliography:
        for i, s in enumerate(results.get('sentences', [])):
            txt = s.get('text', '').strip().lower()
            if txt in ["references", "bibliography", "works cited", "reference list"]:
                bib_idx = i
                break
                
    valid_sentences = 0
    plag_sentences = 0
    t_scores = {'internet': 0, 'publications': 0, 'student_papers': 0}
    
    source_counts = {}
    
    # Process Fix 6 & Filters
    publishers = ['springer.com', 'routledge.com', 'tandfonline.com', 'jstor.org', 'wiley.com', 'sciencedirect.com', 'pubmed', 'ieeexplore', 'dl.acm.org', 'academic.oup']
    
    sentences = results.get('sentences', [])
    for i, s in enumerate(sentences):
        if i >= bib_idx and req.exclude_bibliography:
            s['is_plagiarized'] = False
            
        txt = s.get('text', '').strip()
        
        if req.exclude_quotes and txt.startswith('"') and txt.endswith('"'):
            s['is_plagiarized'] = False
            
        word_count = len(txt.split())
        if req.min_match_words > 0 and word_count < req.min_match_words:
            s['is_plagiarized'] = False
            
        valid_sentences += 1
        if s.get('is_plagiarized'):
            plag_sentences += 1
            sid = s.get('source_id')
            if sid:
                source_counts[sid] = source_counts.get(sid, 0) + word_count
                
            # Classify source types properly (Fix 6)
            source_rec_name = s.get('matched_source', '').lower()
            if any(p in source_rec_name for p in publishers):
                t_scores['publications'] += word_count
            elif "submitted to" in source_rec_name or "internal" in source_rec_name:
                t_scores['student_papers'] += word_count
            else:
                t_scores['internet'] += word_count
            
    # Recalculate scores
    total_words = sum(len(s.get('text', '').split()) for s in sentences)
    if total_words > 0:
        new_plag_score = int((sum(source_counts.values()) / total_words) * 100)
    else:
        new_plag_score = 0
        
    for k in t_scores:
        t_scores[k] = int((t_scores[k] / total_words) * 100) if total_words > 0 else 0
        
    results['sentences'] = sentences
    results['plagiarismScore'] = new_plag_score
    results['turnitin_scores'] = t_scores
    
    # Recalculate match overview
    for m in results.get('match_overview', []):
        sid = m.get('id')
        src_name = m.get('source', '')
        
        # apply Fix 6 to match overview type
        lower_name = src_name.lower()
        if any(p in lower_name for p in publishers):
            m['type'] = "Publication"
        elif "submitted to" in lower_name:
            m['type'] = "Student Paper"
        else:
            m['type'] = "Internet Source"
            
        if sid in source_counts:
            pwd = int((source_counts[sid] / total_words) * 100) if total_words > 0 else 0
            m['percentage'] = pwd
        else:
            m['percentage'] = 0
            
    results['match_overview'] = [m for m in results.get('match_overview', []) if m.get('percentage', 0) > 0]
    
    return results
