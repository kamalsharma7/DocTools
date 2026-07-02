"""
Example usage of the PDF & Image Converter API
Demonstrates how to use the API programmatically
"""

import requests
import json
from pathlib import Path

# API Base URL
API_BASE_URL = "http://localhost:8000"


class PDFConverterClient:
    """Client for interacting with PDF Converter API"""
    
    def __init__(self, base_url=API_BASE_URL):
        self.base_url = base_url
    
    def merge_pdfs(self, pdf_files, output_name="merged.pdf"):
        """Merge multiple PDFs"""
        files = [("files", open(pdf, "rb")) for pdf in pdf_files]
        response = requests.post(f"{self.base_url}/merge", files=files)
        return response.json()
    
    def split_pdf(self, pdf_file, page_ranges=None):
        """Split PDF by pages or ranges"""
        files = {"file": open(pdf_file, "rb")}
        data = {}
        if page_ranges:
            data["page_ranges"] = json.dumps(page_ranges)
        response = requests.post(f"{self.base_url}/split", files=files, data=data)
        return response.json()
    
    def compress_pdf(self, pdf_file, quality=50):
        """Compress PDF"""
        files = {"file": open(pdf_file, "rb")}
        data = {"quality": quality}
        response = requests.post(f"{self.base_url}/compress", files=files, data=data)
        return response.json()
    
    def rotate_pdf(self, pdf_file, rotation=90):
        """Rotate PDF pages"""
        files = {"file": open(pdf_file, "rb")}
        data = {"rotation": rotation}
        response = requests.post(f"{self.base_url}/rotate", files=files, data=data)
        return response.json()
    
    def remove_pages(self, pdf_file, pages):
        """Remove specific pages"""
        files = {"file": open(pdf_file, "rb")}
        data = {"pages": json.dumps(pages)}
        response = requests.post(f"{self.base_url}/remove-pages", files=files, data=data)
        return response.json()
    
    def extract_text(self, pdf_file):
        """Extract text from PDF"""
        files = {"file": open(pdf_file, "rb")}
        response = requests.post(f"{self.base_url}/extract-text", files=files)
        return response.json()
    
    def pdf_to_word(self, pdf_file):
        """Convert PDF to Word"""
        files = {"file": open(pdf_file, "rb")}
        response = requests.post(f"{self.base_url}/pdf-to-word", files=files)
        return response.json()
    
    def pdf_to_jpg(self, pdf_file, dpi=200):
        """Convert PDF to JPG images"""
        files = {"file": open(pdf_file, "rb")}
        data = {"dpi": dpi}
        response = requests.post(f"{self.base_url}/pdf-to-jpg", files=files, data=data)
        return response.json()
    
    def jpg_to_pdf(self, image_files):
        """Convert JPG images to PDF"""
        files = [("files", open(img, "rb")) for img in image_files]
        response = requests.post(f"{self.base_url}/jpg-to-pdf", files=files)
        return response.json()
    
    def download_file(self, filename, output_path):
        """Download processed file"""
        response = requests.get(f"{self.base_url}/download/{filename}")
        if response.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(response.content)
            return True
        return False


# Example usage
if __name__ == "__main__":
    client = PDFConverterClient()
    
    # Example 1: Extract text from PDF
    print("Example 1: Extract text from PDF")
    # result = client.extract_text("sample.pdf")
    # if result.get("status") == "success":
    #     print(f"Extracted text: {result['text'][:100]}...")
    
    # Example 2: Convert PDF to Word
    print("\nExample 2: Convert PDF to Word")
    # result = client.pdf_to_word("sample.pdf")
    # if result.get("status") == "success":
    #     client.download_file(result["file"], "output.docx")
    #     print(f"Downloaded: output.docx")
    
    # Example 3: Compress PDF
    print("\nExample 3: Compress PDF")
    # result = client.compress_pdf("sample.pdf", quality=50)
    # if result.get("status") == "success":
    #     client.download_file(result["file"], "compressed.pdf")
    #     print(f"Downloaded: compressed.pdf")
    
    # Example 4: Convert JPG to PDF
    print("\nExample 4: Convert JPG images to PDF")
    # result = client.jpg_to_pdf(["image1.jpg", "image2.jpg"])
    # if result.get("status") == "success":
    #     client.download_file(result["file"], "output.pdf")
    #     print(f"Downloaded: output.pdf")
    
    print("\nAPI Health Check:")
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"API Status: {response.json()}")
