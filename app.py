import streamlit as st
import requests
import os
import json
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="PDF & Image Converter Pro",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Base URL
API_BASE_URL = "http://localhost:8000"

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .success {
        color: #28a745;
    }
    .error {
        color: #dc3545;
    }
    </style>
""", unsafe_allow_html=True)

# Title and description
st.title("📄 PDF & Image Converter Pro")
st.markdown("Production-grade PDF and image processing toolkit")
st.divider()

# Sidebar for navigation
with st.sidebar:
    try:
        st.image("https://img.icons8.com/color/96/000000/pdf.png", width=80)
    except:
        pass
    st.header("Operations")
    
    operation = st.radio(
        "Select Operation",
        [
            "🔗 Merge PDFs",
            "✂️ Split PDF",
            "📦 Compress PDF",
            "🔄 Rotate PDF",
            "🗑️ Remove Pages",
            "↕️ Rearrange Pages",
            "🔒 Lock PDF",
            "🔓 Unlock PDF",
            "💧 Watermark PDF",
            "✍️ Sign PDF",
            "🖼️ Extract Images",
            "📝 Extract Text",
            "📘 PDF to Word",
            "🎯 PDF to PPT",
            "📊 PDF to Excel",
            "🖼️ PDF to JPG",
            "📄 JPG to PDF"
        ]
    )
    st.divider()
    st.info("💡 All files are processed locally and automatically deleted after download.")


def check_api_health():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def make_request(endpoint, files=None, data=None):
    """Make API request with error handling"""
    try:
        response = requests.post(
            f"{API_BASE_URL}{endpoint}",
            files=files,
            data=data,
            timeout=300  # Increased timeout for large files
        )
        
        if response.status_code != 200:
            try:
                error_detail = response.json().get('detail', 'Unknown error')
            except:
                error_detail = response.text
            st.error(f"❌ Error: {error_detail}")
            return None
        
        return response.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to API server. Make sure it's running:\n`python api/main.py`")
        return None
    except requests.exceptions.Timeout:
        st.error("❌ Request timed out. Try with a smaller file or contact support.")
        return None
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        return None


def download_file(filename):
    """Download file from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/download/{filename}", timeout=60)
        if response.status_code != 200:
            st.error(f"❌ Download failed with status code {response.status_code}")
            return None
        return response.content
    except Exception as e:
        st.error(f"❌ Download error: {str(e)}")
        return None


# Check API health
if not check_api_health():
    st.error("🔴 **API Server is not running!**\n\nPlease start it with:\n```bash\npython api/main.py\n```")
    st.stop()

st.success("🟢 API Server is running")

# Main content area
col1, col2 = st.columns([3, 1])

with col1:
    st.subheader(operation)

with col2:
    if st.button("🔄 Refresh"):
        st.rerun()

st.divider()

# ==================== MERGE PDFs ====================
if operation == "🔗 Merge PDFs":
    st.markdown("Combine multiple PDF files into one")
    
    col1, col2 = st.columns(2)
    with col1:
        uploaded_files = st.file_uploader(
            "Upload PDF files to merge",
            type="pdf",
            accept_multiple_files=True,
            key="merge_files"
        )
    
    with col2:
        if uploaded_files:
            st.info(f"📦 {len(uploaded_files)} file(s) selected")
    
    if st.button("🚀 Merge PDFs", key="merge_btn"):
        if uploaded_files and len(uploaded_files) >= 2:
            with st.spinner("⏳ Merging PDFs..."):
                files = [("files", f) for f in uploaded_files]
                result = make_request("/merge", files=files)
                
                if result and result.get("status") == "success":
                    st.success("✅ Merge completed!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download Merged PDF",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/pdf"
                        )
        else:
            st.warning("⚠️ Please upload at least 2 PDF files")


# ==================== SPLIT PDF ====================
elif operation == "✂️ Split PDF":
    st.markdown("Split PDF into separate pages or custom ranges")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="split_file")
        if uploaded_file:
            st.success(f"✅ File loaded: {uploaded_file.name}")
    
    with col2:
        split_mode = st.radio("Split mode", ["Individual pages", "Custom ranges"])
        ranges_json = None
        if split_mode == "Custom ranges":
            ranges_json = st.text_area(
                "Enter page ranges (JSON format)",
                value='[[1, 5], [6, 10]]',
                height=100
            )
    
    if st.button("🚀 Split PDF", key="split_btn"):
        if uploaded_file:
            with st.spinner("⏳ Splitting PDF..."):
                files = {"file": uploaded_file}
                data = {}
                if split_mode == "Custom ranges" and ranges_json:
                    data["page_ranges"] = ranges_json
                
                result = make_request("/split", files=files, data=data)
                
                if result and result.get("status") == "success":
                    st.success(f"✅ Split completed! {result['count']} file(s) created")
                    for file_path in result['files'][:10]:  # Show first 10
                        col1, col2 = st.columns([4, 1])
                        with col1:
                            st.text(f"📄 {file_path}")
                        with col2:
                            file_content = download_file(file_path)
                            if file_content:
                                st.download_button(
                                    label="📥",
                                    data=file_content,
                                    file_name=os.path.basename(file_path),
                                    key=f"download_{file_path}"
                                )
                    if len(result['files']) > 10:
                        st.info(f"... and {len(result['files']) - 10} more files")
        else:
            st.warning("⚠️ Please upload a PDF file")


# ==================== COMPRESS PDF ====================
elif operation == "📦 Compress PDF":
    st.markdown("Reduce PDF file size")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="compress_file")
        if uploaded_file:
            file_size = uploaded_file.size / 1024 / 1024
            st.info(f"📊 File size: {file_size:.2f} MB")
    
    with col2:
        quality = st.slider("Compression quality", 10, 100, 50)
    
    if st.button("🚀 Compress PDF", key="compress_btn"):
        if uploaded_file:
            with st.spinner("⏳ Compressing PDF..."):
                files = {"file": uploaded_file}
                data = {"quality": quality}
                result = make_request("/compress", files=files, data=data)
                
                if result and result.get("status") == "success":
                    st.success("✅ Compression completed!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download Compressed PDF",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/pdf"
                        )
        else:
            st.warning("⚠️ Please upload a PDF file")


# ==================== ROTATE PDF ====================
elif operation == "🔄 Rotate PDF":
    st.markdown("Rotate all pages in a PDF")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="rotate_file")
        if uploaded_file:
            st.success(f"✅ File loaded: {uploaded_file.name}")
    
    with col2:
        rotation = st.selectbox("Rotation angle", [90, 180, 270])
    
    if st.button("🚀 Rotate PDF", key="rotate_btn"):
        if uploaded_file:
            with st.spinner("⏳ Rotating PDF..."):
                files = {"file": uploaded_file}
                data = {"rotation": rotation}
                result = make_request("/rotate", files=files, data=data)
                
                if result and result.get("status") == "success":
                    st.success("✅ Rotation completed!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download Rotated PDF",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/pdf"
                        )
        else:
            st.warning("⚠️ Please upload a PDF file")


# ==================== REMOVE PAGES ====================
elif operation == "🗑️ Remove Pages":
    st.markdown("Remove specific pages from PDF")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="remove_file")
    
    with col2:
        pages_to_remove = st.text_input(
            "Page numbers to remove (comma-separated)",
            placeholder="e.g., 1,3,5"
        )
    
    if st.button("🚀 Remove Pages", key="remove_btn"):
        if uploaded_file and pages_to_remove:
            with st.spinner("⏳ Removing pages..."):
                try:
                    pages_list = [int(p.strip()) for p in pages_to_remove.split(",")]
                    files = {"file": uploaded_file}
                    data = {"pages": json.dumps(pages_list)}
                    result = make_request("/remove-pages", files=files, data=data)
                    
                    if result and result.get("status") == "success":
                        st.success("✅ Pages removed!")
                        file_content = download_file(result["file"])
                        if file_content:
                            st.download_button(
                                label="📥 Download Modified PDF",
                                data=file_content,
                                file_name=result["file"],
                                mime="application/pdf"
                            )
                except ValueError:
                    st.error("❌ Invalid page numbers format")
        else:
            st.warning("⚠️ Please upload a PDF and specify pages")


# ==================== REARRANGE PAGES ====================
elif operation == "↕️ Rearrange Pages":
    st.markdown("Change the order of pages in PDF")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="rearrange_file")
    
    with col2:
        new_order = st.text_input(
            "New page order (comma-separated)",
            placeholder="e.g., 3,1,2,4"
        )
    
    if st.button("🚀 Rearrange Pages", key="rearrange_btn"):
        if uploaded_file and new_order:
            with st.spinner("⏳ Rearranging pages..."):
                try:
                    order_list = [int(p.strip()) for p in new_order.split(",")]
                    files = {"file": uploaded_file}
                    data = {"order": json.dumps(order_list)}
                    result = make_request("/rearrange-pages", files=files, data=data)
                    
                    if result and result.get("status") == "success":
                        st.success("✅ Pages rearranged!")
                        file_content = download_file(result["file"])
                        if file_content:
                            st.download_button(
                                label="📥 Download Rearranged PDF",
                                data=file_content,
                                file_name=result["file"],
                                mime="application/pdf"
                            )
                except ValueError:
                    st.error("❌ Invalid page order format")
        else:
            st.warning("⚠️ Please upload a PDF and specify order")


# ==================== LOCK PDF ====================
elif operation == "🔒 Lock PDF":
    st.markdown("Encrypt PDF with a password")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="lock_file")
    
    with col2:
        password = st.text_input("Set password", type="password")
    
    if st.button("🚀 Lock PDF", key="lock_btn"):
        if uploaded_file and password:
            with st.spinner("⏳ Locking PDF..."):
                files = {"file": uploaded_file}
                data = {"password": password}
                result = make_request("/lock-pdf", files=files, data=data)
                
                if result and result.get("status") == "success":
                    st.success("✅ PDF locked!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download Locked PDF",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/pdf"
                        )
        else:
            st.warning("⚠️ Please upload a PDF and set a password")


# ==================== UNLOCK PDF ====================
elif operation == "🔓 Unlock PDF":
    st.markdown("Decrypt a password-protected PDF")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="unlock_file")
    
    with col2:
        password = st.text_input("Enter password", type="password")
    
    if st.button("🚀 Unlock PDF", key="unlock_btn"):
        if uploaded_file:
            with st.spinner("⏳ Unlocking PDF..."):
                files = {"file": uploaded_file}
                data = {"password": password}
                result = make_request("/unlock-pdf", files=files, data=data)
                
                if result and result.get("status") == "success":
                    st.success("✅ PDF unlocked!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download Unlocked PDF",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/pdf"
                        )
        else:
            st.warning("⚠️ Please upload a PDF")


# ==================== WATERMARK PDF ====================
elif operation == "💧 Watermark PDF":
    st.markdown("Add text watermark to PDF")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="watermark_file")
    
    with col2:
        watermark_text = st.text_input("Watermark text", placeholder="CONFIDENTIAL")
    
    with col3:
        opacity = st.slider("Opacity", 10, 100, 50)
    
    if st.button("🚀 Add Watermark", key="watermark_btn"):
        if uploaded_file and watermark_text:
            with st.spinner("⏳ Adding watermark..."):
                files = {"file": uploaded_file}
                data = {"text": watermark_text, "opacity": opacity}
                result = make_request("/watermark", files=files, data=data)
                
                if result and result.get("status") == "success":
                    st.success("✅ Watermark added!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download Watermarked PDF",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/pdf"
                        )
        else:
            st.warning("⚠️ Please upload a PDF and enter watermark text")


# ==================== SIGN PDF ====================
elif operation == "✍️ Sign PDF":
    st.markdown("Add signature image to PDF")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="sign_file")
        signature_file = st.file_uploader("Upload signature image", type=["png", "jpg", "jpeg"], key="sig_file")
    
    with col2:
        x = st.number_input("X position", value=100, min_value=0)
        y = st.number_input("Y position", value=100, min_value=0)
    
    if st.button("🚀 Sign PDF", key="sign_btn"):
        if uploaded_file and signature_file:
            with st.spinner("⏳ Signing PDF..."):
                files = {"file": uploaded_file, "signature": signature_file}
                data = {"x": x, "y": y}
                result = make_request("/sign-pdf", files=files, data=data)
                
                if result and result.get("status") == "success":
                    st.success("✅ PDF signed!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download Signed PDF",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/pdf"
                        )
        else:
            st.warning("⚠️ Please upload PDF and signature image")


# ==================== EXTRACT IMAGES ====================
elif operation == "🖼️ Extract Images":
    st.markdown("Extract all images from PDF")
    
    uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="extract_img_file")
    
    if st.button("🚀 Extract Images", key="extract_img_btn"):
        if uploaded_file:
            with st.spinner("⏳ Extracting images..."):
                files = {"file": uploaded_file}
                result = make_request("/extract-images", files=files)
                
                if result and result.get("status") == "success":
                    st.success(f"✅ Extracted {result['count']} image(s)!")
                    for img_path in result['images']:
                        col1, col2 = st.columns([4, 1])
                        with col1:
                            st.text(f"🖼️ {os.path.basename(img_path)}")
                        with col2:
                            img_content = download_file(img_path)
                            if img_content:
                                st.download_button(
                                    label="📥",
                                    data=img_content,
                                    file_name=os.path.basename(img_path),
                                    key=f"download_{img_path}"
                                )
        else:
            st.warning("⚠️ Please upload a PDF file")


# ==================== EXTRACT TEXT ====================
elif operation == "📝 Extract Text":
    st.markdown("Extract all text from PDF")
    
    uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="extract_txt_file")
    
    if st.button("🚀 Extract Text", key="extract_txt_btn"):
        if uploaded_file:
            with st.spinner("⏳ Extracting text..."):
                files = {"file": uploaded_file}
                result = make_request("/extract-text", files=files)
                
                if result and result.get("status") == "success":
                    st.success("✅ Text extracted!")
                    st.text_area("Extracted text:", value=result['text'], height=300)
                    
                    st.download_button(
                        label="📥 Download as TXT",
                        data=result['text'],
                        file_name="extracted_text.txt"
                    )
        else:
            st.warning("⚠️ Please upload a PDF file")


# ==================== PDF TO WORD ====================
elif operation == "📘 PDF to Word":
    st.markdown("Convert PDF to Microsoft Word (.docx)")
    
    uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="pdf_word_file")
    
    if st.button("🚀 Convert to Word", key="pdf_word_btn"):
        if uploaded_file:
            with st.spinner("⏳ Converting to Word..."):
                files = {"file": uploaded_file}
                result = make_request("/pdf-to-word", files=files)
                
                if result and result.get("status") == "success":
                    st.success("✅ Conversion completed!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download Word File",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                        )
        else:
            st.warning("⚠️ Please upload a PDF file")


# ==================== PDF TO PPT ====================
elif operation == "🎯 PDF to PPT":
    st.markdown("Convert PDF to PowerPoint presentation")
    
    uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="pdf_ppt_file")
    
    if st.button("🚀 Convert to PowerPoint", key="pdf_ppt_btn"):
        if uploaded_file:
            with st.spinner("⏳ Converting to PowerPoint..."):
                files = {"file": uploaded_file}
                result = make_request("/pdf-to-ppt", files=files)
                
                if result and result.get("status") == "success":
                    st.success("✅ Conversion completed!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download PowerPoint File",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                        )
        else:
            st.warning("⚠️ Please upload a PDF file")


# ==================== PDF TO EXCEL ====================
elif operation == "📊 PDF to Excel":
    st.markdown("Convert PDF to Excel spreadsheet")
    
    uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="pdf_excel_file")
    
    if st.button("🚀 Convert to Excel", key="pdf_excel_btn"):
        if uploaded_file:
            with st.spinner("⏳ Converting to Excel..."):
                files = {"file": uploaded_file}
                result = make_request("/pdf-to-excel", files=files)
                
                if result and result.get("status") == "success":
                    st.success("✅ Conversion completed!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download Excel File",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
        else:
            st.warning("⚠️ Please upload a PDF file")


# ==================== PDF TO JPG ====================
elif operation == "🖼️ PDF to JPG":
    st.markdown("Convert PDF pages to JPG images")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader("Upload PDF file", type="pdf", key="pdf_jpg_file")
    
    with col2:
        dpi = st.selectbox("Resolution (DPI)", [100, 150, 200, 300], index=2)
    
    if st.button("🚀 Convert to JPG", key="pdf_jpg_btn"):
        if uploaded_file:
            with st.spinner("⏳ Converting to JPG..."):
                files = {"file": uploaded_file}
                data = {"dpi": dpi}
                result = make_request("/pdf-to-jpg", files=files, data=data)
                
                if result and result.get("status") == "success":
                    st.success(f"✅ Converted {result['count']} image(s)!")
                    for img_path in result['images']:
                        col1, col2 = st.columns([4, 1])
                        with col1:
                            st.text(f"🖼️ {os.path.basename(img_path)}")
                        with col2:
                            img_content = download_file(img_path)
                            if img_content:
                                st.download_button(
                                    label="📥",
                                    data=img_content,
                                    file_name=os.path.basename(img_path),
                                    key=f"download_{img_path}"
                                )
        else:
            st.warning("⚠️ Please upload a PDF file")


# ==================== JPG TO PDF ====================
elif operation == "📄 JPG to PDF":
    st.markdown("Convert JPG images to PDF")
    
    uploaded_files = st.file_uploader(
        "Upload JPG images",
        type=["jpg", "jpeg"],
        accept_multiple_files=True,
        key="jpg_pdf_files"
    )
    
    if uploaded_files:
        st.info(f"📦 {len(uploaded_files)} image(s) selected")
    
    if st.button("🚀 Convert to PDF", key="jpg_pdf_btn"):
        if uploaded_files:
            with st.spinner("⏳ Converting to PDF..."):
                files = [("files", f) for f in uploaded_files]
                result = make_request("/jpg-to-pdf", files=files)
                
                if result and result.get("status") == "success":
                    st.success("✅ Conversion completed!")
                    file_content = download_file(result["file"])
                    if file_content:
                        st.download_button(
                            label="📥 Download PDF",
                            data=file_content,
                            file_name=result["file"],
                            mime="application/pdf"
                        )
        else:
            st.warning("⚠️ Please upload at least one JPG image")

# Footer
st.divider()
st.markdown("""
    <div style='text-align: center; color: #888; font-size: 12px; margin-top: 2rem;'>
        <p>🔒 All processing is done locally and files are automatically deleted after download</p>
        <p>Production-grade PDF & Image Converter Pro | v1.0.0</p>
    </div>
""", unsafe_allow_html=True)
