import os
from typing import List, Optional
from PyPDF2 import PdfReader, PdfWriter
from pdf2image import convert_from_path
from pdf2docx.converter import Converter
from pptx import Presentation
from pptx.util import Inches
from PIL import Image, ImageDraw, ImageFont
import openpyxl
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import pikepdf
import io

try:
    from docx import Document
except ImportError:
    Document = None


class PDFOperations:
    """Production-grade PDF operations handler"""
    
    @staticmethod
    def merge_pdfs(file_paths: List[str], output_path: str) -> str:
        """Merge multiple PDFs into one"""
        try:
            writer = PdfWriter()
            
            for file_path in file_paths:
                reader = PdfReader(file_path)
                for page in reader.pages:
                    writer.add_page(page)
            
            with open(output_path, 'wb') as output_file:
                writer.write(output_file)
            
            return output_path
        except Exception as e:
            raise Exception(f"Error merging PDFs: {str(e)}")
    
    @staticmethod
    def split_pdf(file_path: str, output_dir: str, page_ranges: Optional[List[tuple]] = None) -> List[str]:
        """Split PDF into separate files or by page ranges"""
        try:
            reader = PdfReader(file_path)
            total_pages = len(reader.pages)
            
            if not page_ranges:
                # Split each page into separate file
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
                # Split by ranges
                output_files = []
                for idx, (start, end) in enumerate(page_ranges):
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
            reader = PdfReader(file_path)
            writer = PdfWriter()
            
            for page in reader.pages:
                page.compress_content_streams()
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
            reader = PdfReader(file_path)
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
            reader = PdfReader(file_path)
            writer = PdfWriter()
            
            for page_num in page_order:
                if 1 <= page_num <= len(reader.pages):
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
            with pikepdf.open(file_path) as pdf:
                pdf.save(output_path, encryption=pikepdf.Encryption(owner=password, user=password))
            return output_path
        except Exception as e:
            raise Exception(f"Error locking PDF: {str(e)}")
    
    @staticmethod
    def unlock_pdf(file_path: str, output_path: str, password: str = "") -> str:
        """Decrypt PDF"""
        try:
            with pikepdf.open(file_path, password=password) as pdf:
                pdf.save(output_path, encryption=pikepdf.Encryption())
            return output_path
        except Exception as e:
            raise Exception(f"Error unlocking PDF: {str(e)}")
    
    @staticmethod
    def add_watermark(file_path: str, output_path: str, watermark_text: str, opacity: int = 50) -> str:
        """Add text watermark to PDF"""
        try:
            reader = PdfReader(file_path)
            writer = PdfWriter()
            
            # Create watermark
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import letter
            
            watermark_buffer = io.BytesIO()
            c = canvas.Canvas(watermark_buffer, pagesize=letter)
            c.setFont("Helvetica", 60)
            c.setFillAlpha(opacity / 100.0)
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
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            reader = PdfReader(file_path)
            extracted_images = []
            img_count = 0
            
            for page_num, page in enumerate(reader.pages):
                if "/XObject" in page["/Resources"]:
                    xobject = page["/Resources"]["/XObject"].get_object()
                    for obj_name in xobject:
                        obj = xobject[obj_name]
                        if obj["/Subtype"] == "/Image":
                            try:
                                image_data = obj.get_data()
                                # Sanitize object name - remove special characters
                                safe_name = str(obj_name).replace("/", "").replace(" ", "_")
                                image_file = os.path.join(output_dir, f"image_page{page_num+1}_{img_count}.png")
                                with open(image_file, "wb") as f:
                                    f.write(image_data)
                                extracted_images.append(image_file)
                                img_count += 1
                            except Exception:
                                # Skip images that can't be extracted
                                continue
            
            return extracted_images
        except Exception as e:
            raise Exception(f"Error extracting images: {str(e)}")
    
    @staticmethod
    def extract_text(file_path: str) -> str:
        """Extract all text from PDF"""
        try:
            reader = PdfReader(file_path)
            text = ""
            
            for page in reader.pages:
                text += page.extract_text() + "\n"
            
            return text
        except Exception as e:
            raise Exception(f"Error extracting text: {str(e)}")
    
    @staticmethod
    def pdf_to_word(file_path: str, output_path: str) -> str:
        """Convert PDF to Word document"""
        try:
            # Ensure output path has .docx extension
            if not output_path.endswith('.docx'):
                output_path = output_path.replace('.pdf', '.docx')
            
            # Try primary conversion method
            try:
                cv = Converter(file_path)
                try:
                    cv.convert(output_path, start=0, end=None)
                finally:
                    cv.close()
                return output_path
            except:
                # Fallback: Extract text and create Word document manually
                if Document:
                    doc = Document()
                    text = PDFOperations.extract_text(file_path)
                    
                    # Split text into paragraphs and add to document
                    for paragraph in text.split('\n'):
                        if paragraph.strip():
                            doc.add_paragraph(paragraph)
                    
                    doc.save(output_path)
                    return output_path
                else:
                    raise
        except Exception as e:
            raise Exception(f"Error converting PDF to Word: {str(e)}")
    
    @staticmethod
    def pdf_to_ppt(file_path: str, output_path: str) -> str:
        """Convert PDF to PowerPoint presentation"""
        try:
            images = convert_from_path(file_path)
            prs = Presentation()
            
            for image in images:
                blank_slide_layout = prs.slide_layouts[6]  # blank layout
                slide = prs.slides.add_slide(blank_slide_layout)
                
                # Save image temporarily
                temp_image_path = "/tmp/temp_image.png"
                image.save(temp_image_path)
                
                # Add image to slide
                left = top = Inches(0)
                pic = slide.shapes.add_picture(temp_image_path, left, top, width=prs.slide_width, height=prs.slide_height)
                
                os.remove(temp_image_path)
            
            prs.save(output_path)
            return output_path
        except Exception as e:
            raise Exception(f"Error converting PDF to PPT: {str(e)}")
    
    @staticmethod
    def pdf_to_excel(file_path: str, output_path: str) -> str:
        """Convert PDF to Excel (basic - extracts text tables)"""
        try:
            reader = PdfReader(file_path)
            wb = openpyxl.Workbook()
            ws = wb.active
            
            row = 1
            for page in reader.pages:
                text = page.extract_text()
                lines = text.split('\n')
                for line in lines:
                    ws.append([line])
                    row += 1
            
            wb.save(output_path)
            return output_path
        except Exception as e:
            raise Exception(f"Error converting PDF to Excel: {str(e)}")
    
    @staticmethod
    def pdf_to_jpg(file_path: str, output_dir: str, dpi: int = 200) -> List[str]:
        """Convert PDF to JPG images"""
        try:
            images = convert_from_path(file_path, dpi=dpi)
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
            images = []
            for img_path in image_paths:
                img = Image.open(img_path)
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                images.append(img)
            
            if images:
                images[0].save(output_path, save_all=True, append_images=images[1:])
            
            return output_path
        except Exception as e:
            raise Exception(f"Error converting JPG to PDF: {str(e)}")
    
    @staticmethod
    def sign_pdf(file_path: str, output_path: str, signature_image_path: str, x: int = 100, y: int = 100) -> str:
        """Add signature image to PDF"""
        try:
            reader = PdfReader(file_path)
            writer = PdfWriter()
            
            # Get the first page to add signature
            first_page = reader.pages[0]
            
            # Create signature overlay
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import letter
            
            sig_buffer = io.BytesIO()
            c = canvas.Canvas(sig_buffer, pagesize=letter)
            c.drawImage(signature_image_path, x, y, width=100, height=50)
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
