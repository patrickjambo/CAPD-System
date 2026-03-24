import re

with open('backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

new_endpoint = """
from app.vector_store import VECTOR_STORE
import uuid

@app.post("/api/upload-reference-book")
async def upload_reference_book(file: UploadFile = File(...), author: str = Form("Unknown"), title: str = Form(None)):
    import fitz
    
    content = await file.read()
    
    # Try to extract text via PyMuPDF
    full_text = ""
    try:
        doc = fitz.open(stream=content, filetype="pdf")
        for page in doc:
            full_text += page.get_text() + " "
        doc.close()
    except Exception as e:
        return {"success": False, "error": str(e)}

    # Chunking into roughly 100 token segments with 20% overlap
    words = full_text.split()
    chunk_size = 100
    overlap = 20
    
    doc_title = title if title else file.filename
    doc_id = str(uuid.uuid4())[:8]

    # Save to dynamic vector store
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i : i + chunk_size])
        if len(chunk.split()) >= 15: # Only store meaningful chunks
            VECTOR_STORE.add_document(
                doc_id=f"{doc_id}_{i}",
                text=chunk,
                metadata={
                    "title": doc_title,
                    "author": author,
                    "filename": file.filename
                }
            )

    return {
        "success": True, 
        "message": f"Successfully ingested {file.filename} into Local Vector Store ({len(VECTOR_STORE.documents)} total chunks available for dynamic scan)."
    }

@app.post("/api/export_pdf")
"""

text = text.replace('@app.post("/api/export_pdf")', new_endpoint)

with open('backend/python-engine/app/main.py', 'w') as f:
    f.write(text)

print("Added /api/upload-reference-book endpoint")
