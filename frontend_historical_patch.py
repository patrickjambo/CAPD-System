import re

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'r') as f:
    text = f.read()

# Update types
new_types = """interface MatchSource {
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
}"""

text = re.sub(r'interface MatchSource \{.*?createdAt\?\: string;\n\}', new_types, text, flags=re.DOTALL)

with open('/home/jambo/CAPD-System/frontend/src/App.tsx', 'w') as f:
    f.write(text)
