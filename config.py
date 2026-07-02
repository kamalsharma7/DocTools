"""
Configuration settings for the application
"""

import os

# Directory settings
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
DOWNLOAD_DIR = os.path.join(os.path.dirname(__file__), "downloads")

# Create directories if they don't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# API settings
API_HOST = "0.0.0.0"
API_PORT = 8000
API_DEBUG = False

# File upload settings
MAX_UPLOAD_SIZE = 500 * 1024 * 1024  # 500MB
ALLOWED_PDF_EXTENSIONS = {".pdf"}
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".gif"}

# Processing settings
DEFAULT_DPI = 200
DEFAULT_COMPRESSION_QUALITY = 50
DEFAULT_WATERMARK_OPACITY = 50

# Streamlit settings
STREAMLIT_API_URL = "http://localhost:8000"
STREAMLIT_PAGE_TITLE = "PDF & Image Converter Pro"
STREAMLIT_PAGE_ICON = "📄"
