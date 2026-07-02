import os
import sys
import tempfile
from typing import List, Optional
from PyPDF2 import PdfReader, PdfWriter
from pptx import Presentation
from pptx.util import Inches
from PIL import Image
import openpyxl
import io
import uuid
import subprocess

# Detect poppler path for pdf2image
POPPLER_PATH = None
try:
    # Try to find poppler in common locations
    result = subprocess.run(['which', 'pdftoppm'], capture_output=True, text=True)
    if result.returncode == 0:
        poppler_bin = result.stdout.strip()
        POPPLER_PATH = os.path.dirname(poppler_bin)
    else:
        # Try homebrew default location
        if os.path.exists('/opt/homebrew/bin/pdftoppm'):
            POPPLER_PATH = '/opt/homebrew/bin'
        elif os.path.exists('/usr/local/bin/pdftoppm'):
            POPPLER_PATH = '/usr/local/bin'
except:
    pass

try:
    from pdf2image import convert_from_path
except ImportError:
    convert_from_path = None

try:
    from pdf2docx.converter import Converter
except ImportError:
    Converter = None

try:
    from docx import Document
except ImportError:
    Document = None

try:
    import pikepdf
except ImportError:
    pikepdf = None

try:
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.lib.pagesizes import letter
except ImportError:
    rl_canvas = None
    letter = None


class PDFOperations:
    """Production-grade PDF operations handler with comprehensive error handling"""
    
    @staticmethod
    def merge_pdfs(file_paths: List[str], output_path: str) -> str:
        """Merge multiple PDFs into one"""
        try:
            if not file_paths:
                raise ValueError("No PDF files provided")
            
            writer = PdfWriter()
            
            for file_path in file_paths:
                if not os.path.exists(file_path):
                    raise FileNotFoundError(f"File not found: {file_path}")
                
                reader = PdfReader(file_path)
                for page in reader.pages:
                    writer.add_page(page)
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'wb') as output_file:
                writer.write(output_file)
            
            return output_path
        except Exception as e:
            raise Exception(f"Error merging PDFs: {str(e)}")
    
    @staticmethod
    def split_pdf(file_path: str, output_dir: str, page_ranges: Optional[List[tuple]] = None) -> List[str]:
        """Split PDF into separate files or by page ranges"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            os.makedirs(output_dir, exist_ok=True)
            reader = PdfReader(file_path)
            total_pages = len(reader.pages)
            
            if not page_ranges:
                output_files = []
                for i, page in enumerate(reader.pages):
                    writer = PdfWriter()
                    writer.add_page(page)
                    output_file = os.path.join(output_dir, f"page_{i+1:03d}.pdf")
                    with open(output_file, 'wb') as f:
                        writer.write(f)
                    output_files.append(output_file)
                return output_files
            else:
                output_files = []
                for idx, (start, end) in enumerate(page_ranges):
                    if start < 1 or end > total_pages:
                        raise ValueError(f"Page range {start}-{end} out of bounds (1-{total_pages})")
                    
                    writer = PdfWriter()
                    for page_num in range(start - 1, min(end, total_pages)):
                        writer.add_page(reader.pages[page_num])
                    output_file = os.path.join(output_dir, f"range_{idx+1}.pdf")
                    with open(output_file, 'wb') as f:
                        writer.write(f)
                    output_files.append(output_file)
                return output_files
        except Exception as e:
            raise Exception(f"Error splitting PDF: {str(e)}")
    
    @staticmethod
    def compress_pdf(file_path: str, output_path: str, quality: int = 50) -> str:
        """Compress PDF file"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            reader = PdfReader(file_path)
            writer = PdfWriter()
            
            for page in reader.pages:
                try:
                    page.compress_content_streams()
                except:
                    pass  # Skip compression if it fails
                writer.add_page(page)
            
            with open(output_path, 'wb') as f:
                writer.write(f)
            
            return output_path
        except Exception as e:
            raise Exception(f"Error compressing PDF: {str(e)}")
    
    @staticmethod
    def rotate_pdf(file_path: str, output_path: str, rotation: int = 90) -> str:
        """Rotate all pages in PDF (90, 180, 270)"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            if rotation not in [90, 180, 270]:
                raise ValueError("Rotation must be 90, 180, or 270 degrees")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            reader = PdfReader(file_path)
            writer = PdfWriter()
            
            for page in reader.pages:
                page.rotate_clockwise(rotation)
                writer.add_page(page)
            
            with open(output_path, 'wb') as f:
                writer.write(f)
            
            return output_path
        except Exception as e:
            raise Exception(f"Error rotating PDF: {str(e)}")
    
    @staticmethod
    def remove_pages(file_path: str, output_path: str, pages_to_remove: List[int]) -> str:
        """Remove specific pages from PDF (1-indexed)"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            reader = PdfReader(file_path)
            total_pages = len(reader.pages)
            
            # Validate page numbers
            for page_num in pages_to_remove:
                if page_num < 1 or page_num > total_pages:
                    raise ValueError(f"Page {page_num} out of bounds (1-{total_pages})")
            
            writer = PdfWriter()
            
            for i, page in enumerate(reader.pages):
                if (i + 1) not in pages_to_remove:
                    writer.add_page(page)
            
            with open(output_path, 'wb') as f:
                writer.write(f)
            
            return output_path
        except Exception as e:
            raise Exception(f"Error removing pages: {str(e)}")
    
    @staticmethod
    def rearrange_pages(file_path: str, output_path: str, page_order: List[int]) -> str:
        """Rearrange pages in PDF (1-indexed)"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            reader = PdfReader(file_path)
            total_pages = len(reader.pages)
            
            # Validate page order
            for page_num in page_order:
                if page_num < 1 or page_num > total_pages:
                    raise ValueError(f"Page {page_num} out of bounds (1-{total_pages})")
            
            writer = PdfWriter()
            
            for page_num in page_order:
                writer.add_page(reader.pages[page_num - 1])
            
            with open(output_path, 'wb') as f:
                writer.write(f)
            
            return output_path
        except Exception as e:
            raise Exception(f"Error rearranging pages: {str(e)}")
    
    @staticmethod
    def lock_pdf(file_path: str, output_path: str, password: str) -> str:
        """Encrypt PDF with password"""
        try:
            if pikepdf is None:
                raise Exception("pikepdf not installed")
            
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            with pikepdf.open(file_path) as pdf:
                pdf.save(output_path, encryption=pikepdf.Encryption(owner=password, user=password))
            
            return output_path
        except Exception as e:
            raise Exception(f"Error locking PDF: {str(e)}")
    
    @staticmethod
    def unlock_pdf(file_path: str, output_path: str, password: str = "") -> str:
        """Decrypt PDF"""
        try:
            if pikepdf is None:
                raise Exception("pikepdf not installed")
            
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            with pikepdf.open(file_path, password=password) as pdf:
                pdf.save(output_path, encryption=pikepdf.Encryption())
            
            return output_path
        except Exception as e:
            raise Exception(f"Error unlocking PDF: {str(e)}")
    
    @staticmethod
    def add_watermark(file_path: str, output_path: str, watermark_text: str, opacity: int = 50) -> str:
        """Add text watermark to PDF"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            if rl_canvas is None:
                raise Exception("reportlab not installed")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            reader = PdfReader(file_path)
            writer = PdfWriter()
            
            # Create watermark
            watermark_buffer = io.BytesIO()
            c = rl_canvas.Canvas(watermark_buffer, pagesize=letter)
            c.setFont("Helvetica", 60)
            c.setFillAlpha(max(0.1, min(1.0, opacity / 100.0)))
            c.rotate(45)
            c.drawString(200, 100, watermark_text)
            c.save()
            watermark_buffer.seek(0)
            
            watermark_reader = PdfReader(watermark_buffer)
            watermark_page = watermark_reader.pages[0]
            
            for page in reader.pages:
                page.merge_page(watermark_page)
                writer.add_page(page)
            
            with open(output_path, 'wb') as f:
                writer.write(f)
            
            return output_path
        except Exception as e:
            raise Exception(f"Error adding watermark: {str(e)}")
    
    @staticmethod
    def extract_images(file_path: str, output_dir: str) -> List[str]:
        """Extract all images from PDF"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            os.makedirs(output_dir, exist_ok=True)
            
            reader = PdfReader(file_path)
            extracted_images = []
            img_count = 0
            
            for page_num, page in enumerate(reader.pages):
                try:
                    resources = page.get("/Resources")
                    if resources is None:
                        continue
                    
                    xobjects = resources.get("/XObject")
                    if xobjects is None:
                        continue
                    
                    xobjects = xobjects.get_object()
                    
                    for obj_name in xobjects:
                        try:
                            obj = xobjects[obj_name].get_object()
                            if obj.get("/Subtype") == "/Image":
                                image_data = obj.get_data()
                                image_file = os.path.join(output_dir, f"image_{page_num+1}_{img_count}.png")
                                with open(image_file, "wb") as f:
                                    f.write(image_data)
                                extracted_images.append(image_file)
                                img_count += 1
                        except:
                            continue
                except:
                    continue
            
            return extracted_images
        except Exception as e:
            raise Exception(f"Error extracting images: {str(e)}")
    
    @staticmethod
    def extract_text(file_path: str) -> str:
        """Extract all text from PDF"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            reader = PdfReader(file_path)
            text = ""
            
            for page_num, page in enumerate(reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                except:
                    text += f"[Error extracting text from page {page_num + 1}]\n"
            
            return text if text else "[No text found in PDF]"
        except Exception as e:
            raise Exception(f"Error extracting text: {str(e)}")
    
    @staticmethod
    def pdf_to_word(file_path: str, output_path: str) -> str:
        """Convert PDF to Word document"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            if not output_path.endswith('.docx'):
                output_path = output_path.replace('.pdf', '.docx')
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Try primary conversion
            if Converter:
                try:
                    cv = Converter(file_path)
                    try:
                        cv.convert(output_path, start=0, end=None)
                    finally:
                        cv.close()
                    return output_path
                except:
                    pass
            
            # Fallback: Extract text and create Word
            if Document:
                doc = Document()
                text = PDFOperations.extract_text(file_path)
                
                for paragraph in text.split('\n'):
                    if paragraph.strip():
                        doc.add_paragraph(paragraph)
                
                doc.save(output_path)
                return output_path
            
            raise Exception("No PDF to Word converter available (install pdf2docx or python-docx)")
        except Exception as e:
            raise Exception(f"Error converting PDF to Word: {str(e)}")
    
    @staticmethod
    def pdf_to_ppt(file_path: str, output_path: str) -> str:
        """Convert PDF to PowerPoint presentation"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            if convert_from_path is None:
                raise Exception("pdf2image not installed")
            
            if POPPLER_PATH is None:
                raise Exception("Poppler not installed. Please install it: brew install poppler")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            images = convert_from_path(file_path, dpi=150, poppler_path=POPPLER_PATH)
            prs = Presentation()
            
            # Get slide dimensions
            slide_width = prs.slide_width
            slide_height = prs.slide_height
            
            for image in images:
                blank_slide_layout = prs.slide_layouts[6]
                slide = prs.slides.add_slide(blank_slide_layout)
                
                # Save image to temp file
                temp_dir = tempfile.gettempdir()
                temp_image_path = os.path.join(temp_dir, f"temp_{uuid.uuid4().hex}.png")
                
                try:
                    image.save(temp_image_path)
                    pic = slide.shapes.add_picture(temp_image_path, 0, 0, width=slide_width, height=slide_height)
                finally:
                    if os.path.exists(temp_image_path):
                        try:
                            os.remove(temp_image_path)
                        except:
                            pass
            
            prs.save(output_path)
            return output_path
        except Exception as e:
            raise Exception(f"Error converting PDF to PPT: {str(e)}")
    
    @staticmethod
    def pdf_to_excel(file_path: str, output_path: str) -> str:
        """Convert PDF to Excel (basic - extracts text)"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            reader = PdfReader(file_path)
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "PDF Content"
            
            row = 1
            for page_num, page in enumerate(reader.pages):
                try:
                    text = page.extract_text()
                    if text:
                        lines = text.split('\n')
                        for line in lines:
                            if line.strip():
                                ws.cell(row=row, column=1, value=line)
                                row += 1
                except:
                    pass
            
            wb.save(output_path)
            return output_path
        except Exception as e:
            raise Exception(f"Error converting PDF to Excel: {str(e)}")
    
    @staticmethod
    def pdf_to_jpg(file_path: str, output_dir: str, dpi: int = 200) -> List[str]:
        """Convert PDF to JPG images"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            if convert_from_path is None:
                raise Exception("pdf2image not installed")
            
            if POPPLER_PATH is None:
                raise Exception("Poppler not installed. Please install it: brew install poppler")
            
            if dpi < 50 or dpi > 600:
                dpi = 200
            
            os.makedirs(output_dir, exist_ok=True)
            
            images = convert_from_path(file_path, dpi=dpi, poppler_path=POPPLER_PATH)
            output_files = []
            
            for i, image in enumerate(images):
                output_file = os.path.join(output_dir, f"page_{i+1:03d}.jpg")
                image.save(output_file, 'JPEG', quality=95)
                output_files.append(output_file)
            
            return output_files
        except Exception as e:
            raise Exception(f"Error converting PDF to JPG: {str(e)}")


class ImageOperations:
    """Image operations handler"""
    
    @staticmethod
    def jpg_to_pdf(image_paths: List[str], output_path: str) -> str:
        """Convert JPG images to PDF"""
        try:
            if not image_paths:
                raise ValueError("No images provided")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            images = []
            for img_path in image_paths:
                if not os.path.exists(img_path):
                    raise FileNotFoundError(f"Image not found: {img_path}")
                
                img = Image.open(img_path)
                
                # Handle different image modes
                if img.mode not in ['RGB', 'L']:
                    img = img.convert('RGB')
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                images.append(img)
            
            if images:
                # Save first image with others as append_images
                if len(images) == 1:
                    images[0].save(output_path, 'PDF')
                else:
                    images[0].save(output_path, 'PDF', save_all=True, append_images=images[1:])
            
            return output_path
        except Exception as e:
            raise Exception(f"Error converting JPG to PDF: {str(e)}")
    
    @staticmethod
    def sign_pdf(file_path: str, output_path: str, signature_image_path: str, x: int = 100, y: int = 100) -> str:
        """Add signature image to PDF"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            if not os.path.exists(signature_image_path):
                raise FileNotFoundError(f"Signature image not found: {signature_image_path}")
            
            if rl_canvas is None:
                raise Exception("reportlab not installed")
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            reader = PdfReader(file_path)
            writer = PdfWriter()
            
            # Get page dimensions from first page
            first_page = reader.pages[0]
            page_width = float(first_page.mediabox[2])
            page_height = float(first_page.mediabox[3])
            
            # Create signature overlay
            sig_buffer = io.BytesIO()
            c = rl_canvas.Canvas(sig_buffer, pagesize=(page_width, page_height))
            
            # Add signature image
            try:
                c.drawImage(signature_image_path, x, y, width=100, height=50, preserveAspectRatio=True)
            except:
                pass  # Skip if image can't be added
            
            c.save()
            sig_buffer.seek(0)
            
            sig_reader = PdfReader(sig_buffer)
            sig_page = sig_reader.pages[0]
            
            first_page.merge_page(sig_page)
            writer.add_page(first_page)
            
            for page in reader.pages[1:]:
                writer.add_page(page)
            
            with open(output_path, 'wb') as f:
                writer.write(f)
            
            return output_path
        except Exception as e:
            raise Exception(f"Error signing PDF: {str(e)}")
