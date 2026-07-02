# PDF & Image Converter Pro

Production-level FastAPI and Streamlit application for advanced PDF and image processing operations.

## Features

### PDF Operations
- ✅ **Merge PDFs** - Combine multiple PDF files
- ✅ **Split PDF** - Split by pages or custom ranges
- ✅ **Compress PDF** - Reduce file size
- ✅ **Rotate PDF** - Rotate pages (90°, 180°, 270°)
- ✅ **Remove Pages** - Delete specific pages
- ✅ **Rearrange Pages** - Change page order
- ✅ **Lock PDF** - Encrypt with password
- ✅ **Unlock PDF** - Decrypt protected PDFs
- ✅ **Watermark PDF** - Add text watermarks
- ✅ **Sign PDF** - Add signature images
- ✅ **Extract Images** - Extract all images from PDF
- ✅ **Extract Text** - Extract all text content

### Conversion Operations
- ✅ **PDF to Word** - Convert PDF to .docx
- ✅ **PDF to PowerPoint** - Convert PDF to .pptx
- ✅ **PDF to Excel** - Convert PDF to .xlsx
- ✅ **PDF to JPG** - Convert pages to images
- ✅ **JPG to PDF** - Create PDF from images

## Architecture

```
project1/
├── api/
│   └── main.py           # FastAPI backend
├── utils/
│   └── pdf_operations.py # PDF/Image processing logic
├── app.py               # Streamlit frontend
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

### Setup

1. **Clone/Navigate to project directory**
```bash
cd /Users/kamalsharma/Documents/project1
```

2. **Create and activate virtual environment** (optional but recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

**Note:** `pdf2image` requires `poppler` installed on your system:

- **macOS:**
```bash
brew install poppler
```

- **Ubuntu/Debian:**
```bash
sudo apt-get install poppler-utils
```

- **Windows:**
Download from: https://github.com/oschwartz10612/poppler-windows/releases/

## Running the Application

### Option 1: Run Both Services (Recommended for Testing)

**Terminal 1 - Start FastAPI Backend:**
```bash
cd /Users/kamalsharma/Documents/project1
python api/main.py
```

The API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

**Terminal 2 - Start Streamlit Frontend:**
```bash
cd /Users/kamalsharma/Documents/project1
streamlit run app.py
```

Streamlit will open in your browser at `http://localhost:8501`

### Option 2: Using uvicorn for FastAPI

```bash
cd /Users/kamalsharma/Documents/project1
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

## Usage

1. **Open Streamlit UI** in your browser (usually auto-opens)
2. **Select an operation** from the sidebar
3. **Upload files** as needed
4. **Configure options** (password, rotation angle, etc.)
5. **Process** by clicking the operation button
6. **Download** the result

## API Endpoints

### PDF Operations
- `POST /merge` - Merge PDFs
- `POST /split` - Split PDF
- `POST /compress` - Compress PDF
- `POST /rotate` - Rotate PDF
- `POST /remove-pages` - Remove pages
- `POST /rearrange-pages` - Rearrange pages
- `POST /lock-pdf` - Encrypt PDF
- `POST /unlock-pdf` - Decrypt PDF
- `POST /watermark` - Add watermark
- `POST /sign-pdf` - Add signature
- `POST /extract-images` - Extract images
- `POST /extract-text` - Extract text

### Conversion Operations
- `POST /pdf-to-word` - PDF to Word
- `POST /pdf-to-ppt` - PDF to PowerPoint
- `POST /pdf-to-excel` - PDF to Excel
- `POST /pdf-to-jpg` - PDF to JPG images
- `POST /jpg-to-pdf` - JPG to PDF

### Utilities
- `GET /download/{filename}` - Download processed file
- `GET /health` - Health check

## File Structure

- **uploads/** - Temporary storage for uploaded files
- **downloads/** - Temporary storage for processed files

Files are automatically cleaned up after download.

## Configuration

### API Host & Port
Edit `api/main.py`:
```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Streamlit Settings
Modify `api_base_url` in `app.py`:
```python
API_BASE_URL = "http://localhost:8000"
```

## Dependencies

- **FastAPI** - Web framework
- **Uvicorn** - ASGI server
- **Streamlit** - UI framework
- **PyPDF2** - PDF manipulation
- **pdf2image** - PDF to image conversion
- **Pillow** - Image processing
- **pdf2docx** - PDF to Word conversion
- **python-pptx** - PowerPoint creation
- **openpyxl** - Excel file handling
- **reportlab** - PDF generation
- **pikepdf** - PDF encryption/decryption

## Error Handling

The application includes comprehensive error handling:
- File format validation
- Connection error handling
- Timeout protection
- User-friendly error messages

## Performance Notes

- Large file processing may take time depending on file size
- Compression quality affects output file size
- High DPI conversion increases processing time
- All operations are performed locally

## Troubleshooting

### Connection Error
Ensure FastAPI backend is running on `localhost:8000`

### Missing poppler
Install poppler:
```bash
# macOS
brew install poppler

# Ubuntu/Debian
sudo apt-get install poppler-utils
```

### File Permission Issues
Ensure `uploads/` and `downloads/` directories exist:
```bash
mkdir -p uploads downloads
```

### Memory Issues
For very large files, consider:
- Splitting the PDF first
- Processing in batches
- Increasing system RAM

## Testing

For testing purposes, you can use cURL to test API endpoints:

```bash
# Merge PDFs
curl -X POST "http://localhost:8000/merge" \
  -F "files=@file1.pdf" \
  -F "files=@file2.pdf"

# Extract text
curl -X POST "http://localhost:8000/extract-text" \
  -F "file=@document.pdf"

# Compress PDF
curl -X POST "http://localhost:8000/compress" \
  -F "file=@document.pdf" \
  -F "quality=50"
```

## License

Testing Version - For development and testing purposes only

## Support

For issues or feature requests, please check the FastAPI documentation at:
https://fastapi.tiangolo.com/

---

**Version**: 1.0.0  
**Status**: Production-Ready  
**Last Updated**: 2024
