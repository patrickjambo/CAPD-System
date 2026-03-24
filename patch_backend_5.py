import re

with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

overview_logic = """    word_count = len(extracted_text.split())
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
    plagiarized_words = set()
    
    internet_words = 0
    publication_words = 0
    student_words = 0
    
    for s in sentence_results:
        if s.matched_source:
            parts = s.matched_source.split("|||")
            src_name = parts[0]
            src_type = parts[1] if len(parts) > 1 else 'Internet Source'
            
            if src_name not in all_sources:
                all_sources[src_name] = {'words': 0, 'type': src_type}
            all_sources[src_name]['words'] += len(s.text.split())
            
            if src_type == 'Internet Source':
                internet_words += len(s.text.split())
            elif src_type == 'Publication':
                publication_words += len(s.text.split())
            elif src_type == 'Student Paper':
                student_words += len(s.text.split())
                
    # Sort sources by percentage
    sorted_sources = sorted(all_sources.items(), key=lambda x: x[1]['words'], reverse=True)
    
    match_overview = []
    source_to_id = {}
    
    for idx, (source, data) in enumerate(sorted_sources):
        src_id = idx + 1
        source_to_id[source] = src_id
        perc = int((data['words'] / total_words) * 100) if total_words > 0 else 0
        if perc < 1: perc = 1 # display <1% handling in UI
        
        color = '#0000ff' # Internet Blue
        if data['type'] == 'Publication': color = '#008080' # Teal / Green
        elif data['type'] == 'Student Paper': color = '#ffc0cb' # Pink / Red
        
        match_overview.append({
            "id": src_id,
            "source": source,
            "type": data['type'],
            "percentage": perc,
            "color": color
        })
        
    for s in sentence_results:
        if s.matched_source:
            parts = s.matched_source.split("|||")
            if parts[0] in source_to_id:
                s.source_id = source_to_id[parts[0]]
            # Also cleanup string for frontend
            s.matched_source = parts[0]
            
    total_sentences = len(sentence_results)"""

text = re.sub(r'    word_count = len\(extracted_text\.split\(\)\).*?total_sentences = len\(sentence_results\)', overview_logic, text, flags=re.DOTALL)

# Add scores to ScanResult init
text = text.replace(
    'sentences=sentence_results, match_overview=match_overview, stats=advanced_stats, createdAt=db_record.created_at',
    'file_size_kb=file_size_kb, characterCount=char_count, turnitin_scores=TurnitinScores(internet=int(internet_words/total_words*100) if total_words>0 else 0, publications=int(publication_words/total_words*100) if total_words>0 else 0, student_papers=int(student_words/total_words*100) if total_words>0 else 0), sentences=sentence_results, match_overview=match_overview, stats=advanced_stats, createdAt=db_record.created_at'
)


with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'w') as f:
    f.write(text)
