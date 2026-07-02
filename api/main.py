import os
import sys
import uuid
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import shutil

# Add parent directory to path so utils module can be imported
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.pdf_operations import PDFOperations, ImageOperations

app = FastAPI(title="PDF & Image Operations API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
UPLOAD_DIR = "uploads"
DOWNLOAD_DIR = "downloads"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


# Request models
class PageRange(BaseModel):
    start: int
    end: int


# Helper functions
def save_upload_file(upload_file: UploadFile) -> str:
    """Save uploaded file and return path"""
    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}_{upload_file.filename}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    
    return file_path


def get_download_file(file_path: str) -> str:
    """Move file to download directory and return path"""
    file_name = os.path.basename(file_path)
    download_path = os.path.join(DOWNLOAD_DIR, file_name)
    shutil.move(file_path, download_path)
    return download_path


# API Endpoints

@app.post("/merge")
async def merge_pdfs(files: List[UploadFile] = File(...)):
    """Merge multiple PDFs into one"""
    try:
        file_paths = []
        for file in files:
            if not file.filename.lower().endswith('.pdf'):
                raise HTTPException(status_code=400, detail="All files must be PDF")
            file_paths.append(save_upload_file(file))
        
        output_file = os.path.join(UPLOAD_DIR, f"merged_{uuid.uuid4().hex}.pdf")
        result = PDFOperations.merge_pdfs(file_paths, output_file)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/split")
async def split_pdf(file: UploadFile = File(...), page_ranges: Optional[str] = Form(None)):
    """Split PDF by page ranges or into individual pages"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        output_dir = os.path.join(DOWNLOAD_DIR, f"split_{uuid.uuid4().hex}")
        os.makedirs(output_dir, exist_ok=True)
        
        ranges = None
        if page_ranges:
            import json
            ranges = [tuple(r) for r in json.loads(page_ranges)]
        
        results = PDFOperations.split_pdf(file_path, output_dir, ranges)
        
        # Return relative paths from downloads directory
        relative_paths = [os.path.relpath(f, DOWNLOAD_DIR) for f in results]
        
        return {
            "status": "success",
            "files": relative_paths,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/compress")
async def compress_pdf(file: UploadFile = File(...), quality: int = Form(50)):
    """Compress PDF file"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        output_file = os.path.join(UPLOAD_DIR, f"compressed_{uuid.uuid4().hex}.pdf")
        result = PDFOperations.compress_pdf(file_path, output_file, quality)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/rotate")
async def rotate_pdf(file: UploadFile = File(...), rotation: int = Form(90)):
    """Rotate PDF pages"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        if rotation not in [90, 180, 270]:
            raise HTTPException(status_code=400, detail="Rotation must be 90, 180, or 270")
        
        file_path = save_upload_file(file)
        output_file = os.path.join(UPLOAD_DIR, f"rotated_{uuid.uuid4().hex}.pdf")
        result = PDFOperations.rotate_pdf(file_path, output_file, rotation)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/remove-pages")
async def remove_pages(file: UploadFile = File(...), pages: str = Form(...)):
    """Remove specific pages from PDF"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        import json
        pages_list = json.loads(pages)
        file_path = save_upload_file(file)
        output_file = os.path.join(UPLOAD_DIR, f"removed_{uuid.uuid4().hex}.pdf")
        result = PDFOperations.remove_pages(file_path, output_file, pages_list)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/rearrange-pages")
async def rearrange_pages(file: UploadFile = File(...), order: str = Form(...)):
    """Rearrange pages in PDF"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        import json
        order_list = json.loads(order)
        file_path = save_upload_file(file)
        output_file = os.path.join(UPLOAD_DIR, f"rearranged_{uuid.uuid4().hex}.pdf")
        result = PDFOperations.rearrange_pages(file_path, output_file, order_list)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/lock-pdf")
async def lock_pdf(file: UploadFile = File(...), password: str = Form(...)):
    """Encrypt PDF with password"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        output_file = os.path.join(UPLOAD_DIR, f"locked_{uuid.uuid4().hex}.pdf")
        result = PDFOperations.lock_pdf(file_path, output_file, password)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/unlock-pdf")
async def unlock_pdf(file: UploadFile = File(...), password: str = Form("")):
    """Decrypt PDF"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        output_file = os.path.join(UPLOAD_DIR, f"unlocked_{uuid.uuid4().hex}.pdf")
        result = PDFOperations.unlock_pdf(file_path, output_file, password)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/watermark")
async def watermark_pdf(file: UploadFile = File(...), text: str = Form(...), opacity: int = Form(50)):
    """Add watermark to PDF"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        output_file = os.path.join(UPLOAD_DIR, f"watermarked_{uuid.uuid4().hex}.pdf")
        result = PDFOperations.add_watermark(file_path, output_file, text, opacity)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/sign-pdf")
async def sign_pdf(
    file: UploadFile = File(...),
    signature: UploadFile = File(...),
    x: int = Form(100),
    y: int = Form(100)
):
    """Add signature to PDF"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        sig_path = save_upload_file(signature)
        output_file = os.path.join(UPLOAD_DIR, f"signed_{uuid.uuid4().hex}.pdf")
        result = PDFOperations.sign_pdf(file_path, output_file, sig_path, x, y)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/extract-images")
async def extract_images(file: UploadFile = File(...)):
    """Extract images from PDF"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        output_dir = os.path.join(DOWNLOAD_DIR, f"images_{uuid.uuid4().hex}")
        os.makedirs(output_dir, exist_ok=True)
        
        results = PDFOperations.extract_images(file_path, output_dir)
        
        # Return relative paths from downloads directory
        relative_paths = [os.path.relpath(f, DOWNLOAD_DIR) for f in results]
        
        return {
            "status": "success",
            "images": relative_paths,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/extract-text")
async def extract_text(file: UploadFile = File(...)):
    """Extract text from PDF"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        text = PDFOperations.extract_text(file_path)
        
        return {"status": "success", "text": text}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/pdf-to-word")
async def pdf_to_word(file: UploadFile = File(...)):
    """Convert PDF to Word"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        output_file = os.path.join(UPLOAD_DIR, f"converted_{uuid.uuid4().hex}.docx")
        result = PDFOperations.pdf_to_word(file_path, output_file)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/pdf-to-ppt")
async def pdf_to_ppt(file: UploadFile = File(...)):
    """Convert PDF to PowerPoint"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        output_file = os.path.join(UPLOAD_DIR, f"converted_{uuid.uuid4().hex}.pptx")
        result = PDFOperations.pdf_to_ppt(file_path, output_file)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/pdf-to-excel")
async def pdf_to_excel(file: UploadFile = File(...)):
    """Convert PDF to Excel"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        output_file = os.path.join(UPLOAD_DIR, f"converted_{uuid.uuid4().hex}.xlsx")
        result = PDFOperations.pdf_to_excel(file_path, output_file)
        download_path = get_download_file(result)
        
        return {"status": "success", "file": os.path.basename(download_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/pdf-to-jpg")
async def pdf_to_jpg(file: UploadFile = File(...), dpi: int = Form(200)):
    """Convert PDF to JPG images"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        file_path = save_upload_file(file)
        output_dir = os.path.join(DOWNLOAD_DIR, f"jpg_{uuid.uuid4().hex}")
        os.makedirs(output_dir, exist_ok=True)
        
        results = PDFOperations.pdf_to_jpg(file_path, output_dir, dpi)
        
        # Return relative paths from downloads directory
        relative_paths = [os.path.relpath(f, DOWNLOAD_DIR) for f in results]
        
        return {
            "status": "success",
            "images": relative_paths,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/jpg-to-pdf")
async def jpg_to_pdf(files: List[UploadFile] = File(...)):
    """Convert JPG images to PDF"""
    try:
        file_paths = []
        for file in files:
            if not any(file.filename.lower().endswith(ext) for ext in ['.jpg', '.jpeg']):
                raise HTTPException(status_code=400, detail="All files must be JPG/JPEG")
            file_paths.append(save_upload_file(file))
        
        output_file = os.path.join(DOWNLOAD_DIR, f"from_jpg_{uuid.uuid4().hex}.pdf")
        result = ImageOperations.jpg_to_pdf(file_paths, output_file)
        
        return {"status": "success", "file": os.path.basename(result)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/download/{filepath:path}")
async def download_file(filepath: str):
    """Download processed file"""
    try:
        file_path = os.path.join(DOWNLOAD_DIR, filepath)
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        # Get just the filename for the download name
        filename = os.path.basename(file_path)
        
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type='application/octet-stream'
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
