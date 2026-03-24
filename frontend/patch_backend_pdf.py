import re

with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

pdf_endpoint = """
import fitz
import tempfile
import subprocess
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph
from fastapi.responses import FileResponse, JSONResponse

@app.post("/api/export_pdf")
async def export_pdf(file: UploadFile = File(...), results_json: str = Form(...)):
    # Results containing the matches
    results = json.loads(results_json)
    
    filename = file.filename
    ext = filename.lower().split('.')[-1]
    
    file_bytes = await file.read()
    
    with tempfile.TemporaryDirectory() as temp_dir:
        input_path = os.path.join(temp_dir, f"input.{ext}")
        with open(input_path, "wb") as f:
            f.write(file_bytes)
            
        pdf_path = os.path.join(temp_dir, "document.pdf")
        
        # Convert to PDF if necessary
        if ext == "pdf":
            pdf_path = input_path
        elif ext in ["docx", "pptx"]:
            subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf", input_path, "--outdir", temp_dir])
            pdf_path = os.path.join(temp_dir, f"input.pdf")
        else: # Build text pdf using ReportLab
            from reportlab.platypus import SimpleDocTemplate, Paragraph
            from reportlab.lib.styles import getSampleStyleSheet
            doc = SimpleDocTemplate(pdf_path, pagesize=letter)
            styles = getSampleStyleSheet()
            # Extract plain text
            text_content = file_bytes.decode('utf-8', errors='ignore')
            paragraphs = [Paragraph(p, styles['Normal']) for p in text_content.split('\n') if p.strip()]
            doc.build(paragraphs)

        if not os.path.exists(pdf_path):
            return JSONResponse(status_code=500, content={"message": "PDF Conversion failed"})

        # PyMuPDF Highlighting
        doc = fitz.open(pdf_path)
        
        matches = results.get('match_overview', [])
        sentences = results.get('sentences', [])
        
        match_color_map = {}
        for m in matches:
            color_hex = m.get('color', '#000000').lstrip('#')
            r = int(color_hex[0:2], 16) / 255.0
            g = int(color_hex[2:4], 16) / 255.0
            b = int(color_hex[4:6], 16) / 255.0
            match_color_map[m['id']] = (r, g, b)

        for s in sentences:
            if s.get('is_plagiarized') and s.get('source_id'):
                sid = s['source_id']
                text_to_find = s['text']
                color = match_color_map.get(sid, (1.0, 0.75, 0.8)) # Default to pinkish
                
                # Search across all pages
                for page in doc:
                    text_instances = page.search_for(text_to_find)
                    for inst in text_instances:
                        annot = page.add_highlight_annot(inst)
                        annot.set_colors(stroke=color)
                        annot.update()
                        
                        # Add badge
                        badge_rect = fitz.Rect(inst.x0 - 10, inst.y0 - 5, inst.x0 + 5, inst.y0 + 10)
                        free_text = page.add_freetext_annot(badge_rect, str(sid), fontsize=8, fontname="helv", 
                                                            text_color=(1,1,1), fill_color=color)
                        free_text.update()

        out_pdf = os.path.join(temp_dir, "ORIGINALITY_REPORT.pdf")
        doc.save(out_pdf)
        doc.close()
        
        with open(out_pdf, "rb") as f:
            final_bytes = f.read()
            
    from starlette.responses import Response
    return Response(final_bytes, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=ORIGINALITY_REPORT.pdf"})
"""

if "/api/export_pdf" not in text:
    text += pdf_endpoint

with open('/home/jambo/CAPD-System/backend/python-engine/app/main.py', 'w') as f:
    f.write(text)

