import re

with open('backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

# Replace scan_document signature
text = re.sub(
    r'@app\.post\("/api/scan", response_model=ScanResult\)\nasync def scan_document\(file: UploadFile = File\(\.\.\.\), db: Session = Depends\(get_db\)\):',
    '@app.post("/api/scan", response_model=ScanResult)\nasync def scan_document(\n    file: Optional[UploadFile] = File(None),\n    raw_text: Optional[str] = Form(None),\n    db: Session = Depends(get_db)\n):',
    text
)

# Replace the body logic
old_logic = """    content = await file.read()
    
    # Point 35: File Size Boundary Limits Setup
    if len(content) > max_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File exceeds maximum allowed size of {max_mb}MB.")                        
    extracted_text = extract_text_from_file(content, file.filename)                                                         if not extracted_text.strip():
        extracted_text = "Empty document." """

# The line breaks might be weird, so let's do a substring match.
import textwrap

rx = r"content = await file\.read\(\).*?extracted_text = \"Empty document\.\""
replacement = """    filename_to_report = "pasted_text.txt"
    extracted_text = ""

    if file:
        content = await file.read()
        filename_to_report = file.filename
        if len(content) > max_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"File exceeds maximum allowed size of {max_mb}MB.")
        extracted_text = extract_text_from_file(content, file.filename)
    elif raw_text:
        if len(raw_text) > max_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"Text exceeds maximum limitation.")
        extracted_text = raw_text
    else:
         raise HTTPException(status_code=400, detail="Must provide either a file or raw_text.")

    if not extracted_text.strip():
        extracted_text = "Empty document." """

text = re.sub(rx, replacement, text, flags=re.DOTALL)

# Modify the returns
text = text.replace("filename=file.filename,", "filename=filename_to_report,")
text = text.replace("filename=file.filename\n", "filename=filename_to_report\n")
text = text.replace("filename=file.filename)", "filename=filename_to_report)")

# OCR modification
ocr_rx = r"elif extension in \[\"png\", \"jpg\", \"jpeg\"\]:.*?except Exception as e:\n(.*?)text = file_content\.decode\('utf-8', errors='ignore'\)"

ocr_replacement = """        elif extension in ["png", "jpg", "jpeg"]:
            try:
                from PIL import ImageEnhance, ImageOps
                img = Image.open(io.BytesIO(file_content))
                img = ImageOps.grayscale(img)
                enhancer = ImageEnhance.Contrast(img)
                img = enhancer.enhance(2.5) # High contrast for better OCR
                text = pytesseract.image_to_string(img)
            except Exception as e:
                text = "OCR failure."
        else:
            text = file_content.decode('utf-8', errors='ignore')
    except Exception as e:
        text = file_content.decode('utf-8', errors='ignore')"""

text = re.sub(ocr_rx, ocr_replacement, text, flags=re.DOTALL)

with open('backend/python-engine/app/main.py', 'w') as f:
    f.write(text)

