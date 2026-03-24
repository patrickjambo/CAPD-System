import re

with open("backend/python-engine/app/main.py", "r") as f:
    content = f.read()

# I want to inject a ThreadPoolExecutor for fast network checks!
imports_old = "import statistics\nimport uuid"
imports_new = "import statistics\nimport uuid\nimport concurrent.futures"
if "concurrent.futures" not in content:
    content = content.replace(imports_old, imports_new)

# Update the plagiarism loop to be much smarter.
plag_loop_old_regex = r"    for s in raw_sentences:.*?results\.append\(.*?return results, stats"

plag_loop_new = """    results = []
    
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
    
    def parallel_plag_check(payload):
        idx, s = payload
        if len(s.split()) >= 8:
            is_plag = check_plagiarism_online(s)
            return idx, is_plag
        return idx, False

    # Max sentences to check to avoid multi-hour locks
    MAX_CHECKS = 150 
    check_pool = []
    
    step = max(1, len(raw_sentences) // MAX_CHECKS)
    for i in range(0, len(raw_sentences), step):
        check_pool.append((i, raw_sentences[i]))
        
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        for idx, is_plag in executor.map(parallel_plag_check, check_pool):
            if is_plag:
                plag_flags[idx] = True
                
    # Propagation: If sentences around it were skipped but this block is copied, flag neighbors softly!
    for i in range(len(raw_sentences)):
        if plag_flags[i]:
            # Propagate back and forward 2 slots (since we stepped by `step`)
            for j in range(max(0, i - step), min(len(raw_sentences), i + step + 1)):
                if len(raw_sentences[j].split()) > 5:
                    plag_flags[j] = True

    for i, s in enumerate(raw_sentences):
        lower_s = s.lower()
        ai_prob = target_ai_prob
        plag_prob = 0.02
        
        phrase_hits = sum(1 for phrase in ai_phrases if phrase in lower_s)
        if phrase_hits > 0:
            ai_prob += (0.15 * phrase_hits)
            
        words_in_sentence = len(s.split())
        if words_in_sentence < 5: 
            ai_prob = min(ai_prob, 0.40)
            
        ai_prob = max(0.01, min(0.99, ai_prob))
        
        if plag_flags[i]:
            plag_prob = 0.96 # High capacity hit!
            
        results.append(SentenceResult(text=s + ".", is_ai=ai_prob > 0.65, is_plagiarized=plag_prob > 0.80, ai_score=ai_prob, plagiarism_score=plag_prob))
        
    return results, stats"""

content = re.sub(r"    for s in raw_sentences:.*?return results, stats", plag_loop_new, content, flags=re.DOTALL)

with open("backend/python-engine/app/main.py", "w") as f:
    f.write(content)
