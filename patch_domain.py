import re

with open('backend/python-engine/app/plagiarism_scanner.py', 'r') as f:
    text = f.read()

new_functions = """
def get_domain_category(url: str) -> str:
    lower_url = url.lower()
    
    # Advanced Publications
    publications = [
        'ieee.org', 'springer.com', 'nature.com', 'wiley.com', 
        'sciencedirect.com', 'academic.oup.com', 'jstor.org', 
        'tandfonline.com', 'pubmed', 'researchgate.net', 
        'arxiv.org', 'ncbi.nlm.nih.gov', 'mdpi.com', 
        'frontiersin.org', 'plos.org', 'pnas.org', 'acm.org',
        'scholar.google.com', 'scielo.org', 'hindawi.com',
        'sagepub.com', 'biomedcentral.com', 'cambridge.org',
        'bmj.com', 'iop.org', 'thelancet.com', 'ama-assn.org'
    ]
    
    for pub in publications:
        if pub in lower_url:
            return "Publication"
            
    # Student Papers (Universities & Repositories)
    student_repos = [
        'coursehero.com', 'studocu.com', 'academia.edu', 'core.ac.uk', 
        'chegg.com', 'scribd.com', '.edu', '.ac.uk', '.ac.rw', '.ac.ke',
        'thesis', 'dissertation', 'repository', 'handle.net', '.ac.za',
        'student', 'etd.', 'dspace.', 'eprints.'
    ]
    
    for repo in student_repos:
        if repo in lower_url:
            return "Student Paper"
            
    return "Internet Source"

def strip_tags(html_content):
"""

text = text.replace('def strip_tags(html_content):', new_functions)

# Now find the place where it hardcodes "Internet Source" and replace it
replacement = """
                clean_url = url_source.replace('https://', '').replace('http://', '').split('/')[0]
                category = get_domain_category(clean_url)
                match_val = f"{clean_url}|||{category}"
                
                VECTOR_STORE.add_document(
                    doc_id=doc_id,
                    text=snippet,
                    metadata={"title": title, "author": "Web Source", "filename": url_source, "type": category}
                )
"""

text = re.sub(
    r"VECTOR_STORE\.add_document\([\s\S]*?clean_url = url_source\.replace\('https://', ''\)\.replace\('http://', ''\)\.split\('/'\)\[0\]\s*match_val = f\"\{clean_url\}\|\|\|Internet Source\"",
    # Put clean_url generation first as logic implies, but wait, I can just replace the whole block
    r"""clean_url = url_source.replace('https://', '').replace('http://', '').split('/')[0]
                category = get_domain_category(url_source)
                match_val = f"{clean_url}|||{category}"
                
                VECTOR_STORE.add_document(
                    doc_id=doc_id,
                    text=snippet,
                    metadata={"title": title, "author": category, "filename": url_source, "type": category}
                )""",
    text
)

# And fix the wikipedia one
wiki_find = 'res = (True, f"{url_source}|||Internet Source")'
wiki_repl = 'res = (True, f"{url_source}|||Internet Source") # Wikipedia is internet'
text = text.replace(wiki_find, wiki_repl)

with open('backend/python-engine/app/plagiarism_scanner.py', 'w') as f:
    f.write(text)

