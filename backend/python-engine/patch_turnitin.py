import re
import math
import collections

with open('app/main.py', 'r') as f:
    text = f.read()

# 1. Update AdvancedStats to include integrity flags
if "integrity_flags" not in text:
    text = text.replace("structure_uniformity: float", "structure_uniformity: float\n    integrity_flags: Optional[dict] = None")

# 2. Modify `calculate_advanced_metrics` to perform Integrity Flag heuristics
old_calc = """    readability = 206.835 - 1.015 * (word_count / sentence_count) - 84.6 * 1.5
    readability = max(0, min(100, readability))
    
    return AdvancedStats(readability_score=round(readability, 1), burstiness_variance=round(burstiness_stdev, 2), hybrid_entropy=round(perplexity_score, 1), repetition_index=round(repetition_score_normalized, 1), structure_uniformity=round(structure_score, 1))"""

new_calc = """    # --- Turnitin Integrity Flags ---
    # 1. Character Swapping (Homoglyphs: Cyrillic/Greek in Latin text)
    has_homoglyphs = bool(re.search(r'[α-ωΑ-Ωа-яА-Яοоеарсухіκνυ]', text))
    # 2. Hidden Text (Zero-width characters used to pad word counts or evade detection)
    has_hidden = bool(re.search(r'[\u200B-\u200D\uFEFF]', text))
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
    )"""

text = text.replace(old_calc, new_calc)
if "import re" not in text:
    text = "import re\n" + text

with open('app/main.py', 'w') as f:
    f.write(text)

print("Turnitin Integrity Flags injected into API core.")
