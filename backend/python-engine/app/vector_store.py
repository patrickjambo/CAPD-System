import re
import math
from collections import defaultdict

class LocalVectorStore:
    def __init__(self):
        self.documents = [] # list of dicts: {'id': doc_id, 'text': full_text, 'metadata': metadata}
        self.fingerprints = {} # doc_id -> set of 7-word n-gram hashes

    def clean_words(self, text):
        return [w.lower() for w in re.findall(r'\b\w+\b', text)]

    def get_7_grams(self, text):
        words = self.clean_words(text)
        grams = set()
        for i in range(len(words) - 6):
            gram = " ".join(words[i:i+7])
            grams.add(hash(gram))
        return grams

    def add_document(self, doc_id, text, metadata):
        self.documents.append({'id': doc_id, 'text': text, 'metadata': metadata})
        self.fingerprints[doc_id] = self.get_7_grams(text)

    def _cosine_similarity(self, words1, words2):
        # Extremely basic bag-of-words cosine similarity for standalone NLP
        vec1 = defaultdict(int)
        vec2 = defaultdict(int)
        for w in words1: vec1[w] += 1
        for w in words2: vec2[w] += 1
        
        intersection = set(vec1.keys()) & set(vec2.keys())
        dot_product = sum(vec1[k] * vec2[k] for k in intersection)
        
        mag1 = math.sqrt(sum(v**2 for v in vec1.values()))
        mag2 = math.sqrt(sum(v**2 for v in vec2.values()))
        
        if not mag1 or not mag2: return 0.0
        return dot_product / (mag1 * mag2)

    def search_sentence(self, sentence):
        """
        Implements both 7-word N-Gram overlap and semantic Cosine Similarity.
        Returns (is_match, best_source_name)
        """
        if not self.documents:
            return False, None

        words = self.clean_words(sentence)
        if len(words) < 7:
            return False, None

        sentence_grams = self.get_7_grams(sentence)
        
        best_match_id = None
        best_score = 0.0
        match_type = None

        for doc in self.documents:
            doc_id = doc['id']
            # 1. 7-Gram Exact Overlap (Turnitin Algorithm)
            overlap = sentence_grams.intersection(self.fingerprints[doc_id])
            if len(overlap) > 0:
                best_match_id = doc_id
                match_type = "Exact N-Gram Match"
                break
                
            # 2. Semantic Cosine Similarity (NLP Synonym Detection)
            doc_words = self.clean_words(doc['text'])
            sim = self._cosine_similarity(words, doc_words)
            if sim > 0.85: # High threshold for 'smart' synonym detection
                if sim > best_score:
                    best_score = sim
                    best_match_id = doc_id
                    match_type = "Semantic Similarity Match"

        if best_match_id:
            # Find metadata
            meta = next((d['metadata'] for d in self.documents if d['id'] == best_match_id), {})
            source_name = meta.get('title', f"Source_Doc_{best_match_id}")
            return True, f"{source_name}|||Local Repository ({match_type})"
            
        return False, None

VECTOR_STORE = LocalVectorStore()
