#!/usr/bin/env python3
"""
PDF & Image Converter Pro - Operation Reference
Quick reference for all 17 operations
"""

OPERATIONS = {
    "PDF_OPERATIONS": {
        "Merge": {
            "endpoint": "/merge",
            "method": "POST",
            "input": "Multiple PDF files",
            "output": "Single merged PDF",
            "parameters": [],
            "description": "Combine multiple PDF files into one"
        },
        "Split": {
            "endpoint": "/split",
            "method": "POST",
            "input": "PDF file",
            "output": "Multiple PDF files",
            "parameters": ["page_ranges (optional)"],
            "description": "Split PDF into separate pages or custom ranges"
        },
        "Compress": {
            "endpoint": "/compress",
            "method": "POST",
            "input": "PDF file",
            "output": "Compressed PDF file",
            "parameters": ["quality (10-100, default 50)"],
            "description": "Reduce PDF file size"
        },
        "Rotate": {
            "endpoint": "/rotate",
            "method": "POST",
            "input": "PDF file",
            "output": "Rotated PDF file",
            "parameters": ["rotation (90, 180, or 270)"],
            "description": "Rotate all pages in PDF"
        },
        "Remove Pages": {
            "endpoint": "/remove-pages",
            "method": "POST",
            "input": "PDF file",
            "output": "PDF without specified pages",
            "parameters": ["pages (list of page numbers)"],
            "description": "Remove specific pages from PDF"
        },
        "Rearrange Pages": {
            "endpoint": "/rearrange-pages",
            "method": "POST",
            "input": "PDF file",
            "output": "PDF with reordered pages",
            "parameters": ["order (list of page numbers in new order)"],
            "description": "Change the order of pages in PDF"
        },
        "Lock PDF": {
            "endpoint": "/lock-pdf",
            "method": "POST",
            "input": "PDF file",
            "output": "Password-encrypted PDF",
            "parameters": ["password (string)"],
            "description": "Encrypt PDF with password"
        },
        "Unlock PDF": {
            "endpoint": "/unlock-pdf",
            "method": "POST",
            "input": "Encrypted PDF file",
            "output": "Decrypted PDF file",
            "parameters": ["password (string, optional)"],
            "description": "Decrypt password-protected PDF"
        },
        "Watermark": {
            "endpoint": "/watermark",
            "method": "POST",
            "input": "PDF file",
            "output": "PDF with watermark",
            "parameters": ["text (watermark text)", "opacity (10-100)"],
            "description": "Add text watermark to PDF"
        },
        "Sign PDF": {
            "endpoint": "/sign-pdf",
            "method": "POST",
            "input": "PDF file + signature image",
            "output": "Signed PDF",
            "parameters": ["x (position)", "y (position)"],
            "description": "Add signature image to PDF"
        }
    },
    
    "CONTENT_EXTRACTION": {
        "Extract Images": {
            "endpoint": "/extract-images",
            "method": "POST",
            "input": "PDF file",
            "output": "All images from PDF",
            "parameters": [],
            "description": "Extract all images from PDF"
        },
        "Extract Text": {
            "endpoint": "/extract-text",
            "method": "POST",
            "input": "PDF file",
            "output": "Text content",
            "parameters": [],
            "description": "Extract all text from PDF"
        }
    },
    
    "FORMAT_CONVERSION": {
        "PDF to Word": {
            "endpoint": "/pdf-to-word",
            "method": "POST",
            "input": "PDF file",
            "output": "Word document (.docx)",
            "parameters": [],
            "description": "Convert PDF to Microsoft Word"
        },
        "PDF to PowerPoint": {
            "endpoint": "/pdf-to-ppt",
            "method": "POST",
            "input": "PDF file",
            "output": "PowerPoint presentation (.pptx)",
            "parameters": [],
            "description": "Convert PDF to PowerPoint"
        },
        "PDF to Excel": {
            "endpoint": "/pdf-to-excel",
            "method": "POST",
            "input": "PDF file",
            "output": "Excel spreadsheet (.xlsx)",
            "parameters": [],
            "description": "Convert PDF to Excel"
        },
        "PDF to JPG": {
            "endpoint": "/pdf-to-jpg",
            "method": "POST",
            "input": "PDF file",
            "output": "JPG images",
            "parameters": ["dpi (100-300, default 200)"],
            "description": "Convert PDF pages to JPG images"
        },
        "JPG to PDF": {
            "endpoint": "/jpg-to-pdf",
            "method": "POST",
            "input": "JPG/JPEG images",
            "output": "PDF file",
            "parameters": [],
            "description": "Create PDF from JPG images"
        }
    },
    
    "UTILITIES": {
        "Download File": {
            "endpoint": "/download/{filename}",
            "method": "GET",
            "input": "Filename",
            "output": "File download",
            "parameters": ["filename"],
            "description": "Download processed file"
        },
        "Health Check": {
            "endpoint": "/health",
            "method": "GET",
            "input": "None",
            "output": "Status JSON",
            "parameters": [],
            "description": "Check API health status"
        }
    }
}

if __name__ == "__main__":
    print("=" * 70)
    print("PDF & Image Converter Pro - 17 Operations Reference")
    print("=" * 70)
    
    for category, ops in OPERATIONS.items():
        print(f"\n📋 {category.replace('_', ' ')}")
        print("-" * 70)
        
        for op_name, details in ops.items():
            print(f"\n✨ {op_name}")
            print(f"   Endpoint: {details['endpoint']}")
            print(f"   Method: {details['method']}")
            print(f"   Input: {details['input']}")
            print(f"   Output: {details['output']}")
            if details['parameters']:
                print(f"   Parameters: {', '.join(details['parameters'])}")
            print(f"   Description: {details['description']}")
    
    print("\n" + "=" * 70)
    print("Total Operations: 17")
    print("=" * 70)
