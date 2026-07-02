# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies

```bash
cd /Users/kamalsharma/Documents/project1
pip install -r requirements.txt
```

**macOS Only - Install Poppler:**
```bash
brew install poppler
```

### Step 2: Run the Application

**Option A: Automated (Recommended)**
```bash
chmod +x start.sh
./start.sh
```

**Option B: Manual - Terminal 1 (API)**
```bash
python api/main.py
```

**Option B: Manual - Terminal 2 (UI)**
```bash
streamlit run app.py
```

### Step 3: Open in Browser

- **Streamlit UI:** http://localhost:8501
- **API Docs:** http://localhost:8000/docs

---

## 📋 Common Tasks

### Extract Text from PDF
1. Select "📝 Extract Text" from sidebar
2. Upload your PDF
3. Click "🚀 Extract Text"
4. View or download results

### Merge Multiple PDFs
1. Select "🔗 Merge PDFs" from sidebar
2. Upload 2+ PDF files
3. Click "🚀 Merge PDFs"
4. Download merged file

### Convert PDF to Word
1. Select "📘 PDF to Word" from sidebar
2. Upload PDF
3. Click "🚀 Convert to Word"
4. Download .docx file

### Convert Images to PDF
1. Select "📄 JPG to PDF" from sidebar
2. Upload one or more JPG images
3. Click "🚀 Convert to PDF"
4. Download resulting PDF

---

## 🐳 Docker Setup

### Build & Run with Docker

```bash
# Build image
docker build -t pdf-converter:latest .

# Run container
docker run -p 8000:8000 -p 8501:8501 \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/downloads:/app/downloads \
  pdf-converter:latest
```

### Using Docker Compose

```bash
docker-compose up -d
```

---

## 🔌 API Examples

### Using cURL

**Extract Text:**
```bash
curl -X POST "http://localhost:8000/extract-text" \
  -F "file=@document.pdf" | json_pp
```

**Merge PDFs:**
```bash
curl -X POST "http://localhost:8000/merge" \
  -F "files=@file1.pdf" \
  -F "files=@file2.pdf" | json_pp
```

**Convert to JPG:**
```bash
curl -X POST "http://localhost:8000/pdf-to-jpg" \
  -F "file=@document.pdf" \
  -F "dpi=200" | json_pp
```

### Using Python

```python
from example_usage import PDFConverterClient

client = PDFConverterClient()

# Extract text
result = client.extract_text("sample.pdf")
print(result['text'])

# Convert to Word
result = client.pdf_to_word("sample.pdf")
client.download_file(result['file'], "output.docx")

# Compress PDF
result = client.compress_pdf("large.pdf", quality=50)
client.download_file(result['file'], "compressed.pdf")
```

---

## ⚙️ Configuration

Edit settings in `config.py`:
```python
API_PORT = 8000
DEFAULT_DPI = 200
MAX_UPLOAD_SIZE = 500 * 1024 * 1024  # 500MB
```

Edit API settings in `api/main.py`:
```python
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

## 🐛 Troubleshooting

### "Connection refused"
- Make sure API is running: `python api/main.py`
- Check port 8000 is available: `lsof -i :8000`

### "poppler not found"
- macOS: `brew install poppler`
- Ubuntu: `sudo apt-get install poppler-utils`

### "Port already in use"
- API: `lsof -i :8000` then `kill -9 <PID>`
- Streamlit: `lsof -i :8501` then `kill -9 <PID>`

### Large file timeout
- Increase timeout in `api/main.py`
- Process large files in smaller chunks

---

## 📊 Features Summary

| Feature | Status |
|---------|--------|
| Merge PDFs | ✅ |
| Split PDF | ✅ |
| Compress PDF | ✅ |
| Rotate Pages | ✅ |
| Remove Pages | ✅ |
| Rearrange Pages | ✅ |
| Lock/Encrypt | ✅ |
| Unlock/Decrypt | ✅ |
| Watermark | ✅ |
| Add Signature | ✅ |
| Extract Images | ✅ |
| Extract Text | ✅ |
| PDF → Word | ✅ |
| PDF → PowerPoint | ✅ |
| PDF → Excel | ✅ |
| PDF → JPG | ✅ |
| JPG → PDF | ✅ |

---

## 📝 Notes

- All files are processed locally on your machine
- Temporary files are automatically cleaned up
- No data is sent to external servers
- Suitable for production use with proper security measures

---

**Need help?** Check the full documentation in `README.md`
