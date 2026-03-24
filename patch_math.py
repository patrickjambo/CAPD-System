import re

with open('backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

# Fix sub-scores scaling
math_patch = """
    # Scale sub-category scores to ensure they do not exceed overall deduplicated score
    t_internet = int((internet_words / total_words)*100) if total_words > 0 else 0
    t_pubs = int((publication_words / total_words)*100) if total_words > 0 else 0
    t_student = int((student_words / total_words)*100) if total_words > 0 else 0
    
    t_sum = t_internet + t_pubs + t_student
    t_scale = overall_score / t_sum if t_sum > overall_score else 1.0
    
    turnitin_scores = {
        "internet": min(overall_score, int(t_internet * t_scale)),
        "publications": min(overall_score, int(t_pubs * t_scale)),
        "student_papers": min(overall_score, int(t_student * t_scale)),
    }
"""

text = re.sub(
    r"# Global Deduplicated Score\s*turnitin_scores = \{[\s\S]*?\}",
    math_patch.strip(),
    text
)

with open('backend/python-engine/app/main.py', 'w') as f:
    f.write(text)
