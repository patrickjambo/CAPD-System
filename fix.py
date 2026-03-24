with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

import re

# Find the # Propagation block up to return results, stats
bad_block = re.search(r'    # Propagation\n    for i in range\(len\(raw_sentences\)\):.*?\n    return results, stats', text, re.DOTALL).group(0)

# Replace it with the correct structure:
corrected = """    # Propagation: If sentences around it were skipped but this block is copied, flag neighbors softly!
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
            text=s + ".", 
            is_ai=ai_prob > 0.65, 
            is_plagiarized=plag_prob > 0.80, 
            ai_score=ai_prob, 
            plagiarism_score=plag_prob,
            matched_source=plag_sources[i] if plag_flags[i] else None
        ))
        
    return results, stats"""

new_text = text.replace(bad_block, corrected)

with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'w') as f:
    f.write(new_text)

