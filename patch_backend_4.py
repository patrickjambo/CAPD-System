import re

with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

# Models
new_models = """class MatchSource(BaseModel):
    id: int
    source: str
    type: str
    percentage: int
    color: str

class TurnitinScores(BaseModel):
    internet: int
    publications: int
    student_papers: int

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
    createdAt: Optional[datetime] = None"""

# I need to do a targeted replacement for the old models
text = re.sub(r'class MatchSource\(BaseModel\):.*?createdAt: Optional\[datetime\] = None', new_models, text, flags=re.DOTALL)

with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'w') as f:
    f.write(text)
