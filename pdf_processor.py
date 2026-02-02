import streamlit as st
import re
from io import BytesIO

try:
    import fitz  # from PyMuPDF
except Exception as e:
    st.error(
        "PyMuPDF (pymupdf) is not installed correctly. "
        "Run: pip uninstall -y fitz && pip install --upgrade pymupdf"
    )
    raise


# ------------ Helpers ------------ #

def _open_doc_from_uploaded(uploaded_file):
    """Safely open a Streamlit UploadedFile with PyMuPDF."""
    uploaded_file.seek(0)
    data = uploaded_file.read()
    uploaded_file.seek(0)
    return fitz.open(stream=data, filetype="pdf"), data


# ------------ Public API ------------ #

def validate_pdf(uploaded_file) -> bool:
    """Validate if the uploaded file is a valid PDF."""
    try:
        uploaded_file.seek(0)
        # Quick magic-bytes check
        if not uploaded_file.read(5).startswith(b"%PDF-"):
            uploaded_file.seek(0)
            return False
        uploaded_file.seek(0)

        # Try to open via PyMuPDF
        doc, _ = _open_doc_from_uploaded(uploaded_file)
        doc.close()
        return True

    except Exception as e:
        st.warning(f"PDF validation failed: {e}")
        return False


def extract_text_from_pdf(uploaded_file) -> str:
    """Extract text content from PDF file - optimized for speed."""
    try:
        doc, _ = _open_doc_from_uploaded(uploaded_file)

        extracted_text = []
        max_pages = min(doc.page_count, 50)  # cap for speed

        for page_num in range(max_pages):
            page = doc.load_page(page_num)
            # "text" is fastest + good enough for LLM input
            page_text = page.get_text("text").strip()
            if page_text:
                extracted_text.append(page_text)

        doc.close()

        text = "\n\n".join(extracted_text)
        # light cleanup
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        text = re.sub(r' +', ' ', text)

        return text.strip()

    except Exception as e:
        st.error(f"Error extracting text from PDF: {e}")
        raise


def clean_extracted_text(text: str) -> str:
    """Clean and format extracted text."""
    try:
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        text = re.sub(r' +', ' ', text)
        text = text.replace('\x0c', '\n').replace('\xa0', ' ')

        lines = []
        for line in text.split('\n'):
            line = line.strip()
            if len(line) >= 3 or line == "" or line.startswith('---'):
                lines.append(line)

        cleaned = '\n'.join(lines)
        cleaned = re.sub(r'\n\n\n+', '\n\n', cleaned)

        return cleaned.strip()

    except Exception as e:
        st.warning(f"Text cleaning error: {e}")
        return text


def get_pdf_metadata(uploaded_file) -> dict:
    """Extract metadata from PDF file."""
    try:
        doc, data = _open_doc_from_uploaded(uploaded_file)
        meta = doc.metadata or {}
        page_count = doc.page_count
        file_size = len(data)
        doc.close()

        return {
            'title': meta.get('title', 'Unknown'),
            'author': meta.get('author', 'Unknown'),
            'subject': meta.get('subject', 'Unknown'),
            'creator': meta.get('creator', 'Unknown'),
            'producer': meta.get('producer', 'Unknown'),
            'creation_date': meta.get('creationDate', 'Unknown'),
            'modification_date': meta.get('modDate', 'Unknown'),
            'page_count': page_count,
            'file_size': file_size
        }

    except Exception as e:
        st.warning(f"Error extracting PDF metadata: {e}")
        return {
            'title': 'Unknown',
            'author': 'Unknown',
            'subject': 'Unknown',
            'creator': 'Unknown',
            'producer': 'Unknown',
            'creation_date': 'Unknown',
            'modification_date': 'Unknown',
            'page_count': 0,
            'file_size': 0
        }


def extract_text_by_page(uploaded_file) -> dict:
    """Extract text from PDF and return page-by-page breakdown."""
    try:
        doc, _ = _open_doc_from_uploaded(uploaded_file)
        pages_text = {}

        for i in range(doc.page_count):
            page = doc.load_page(i)
            raw = page.get_text("text")
            cleaned = clean_extracted_text(raw)
            pages_text[i + 1] = {
                'text': cleaned,
                'char_count': len(cleaned),
                'word_count': len(cleaned.split()) if cleaned else 0
            }

        doc.close()
        return pages_text

    except Exception as e:
        st.error(f"Error extracting text by page: {e}")
        raise


def search_text_in_pdf(uploaded_file, search_term: str, case_sensitive: bool = False) -> list:
    """Search for specific text in PDF and return matches with page numbers."""
    try:
        pages = extract_text_by_page(uploaded_file)
        matches = []

        for page_num, page_data in pages.items():
            text = page_data['text']
            haystack = text if case_sensitive else text.lower()
            needle = search_term if case_sensitive else search_term.lower()

            start = 0
            while True:
                pos = haystack.find(needle, start)
                if pos == -1:
                    break

                context_start = max(0, pos - 100)
                context_end = min(len(text), pos + len(search_term) + 100)
                context = text[context_start:context_end]

                matches.append({
                    'page': page_num,
                    'position': pos,
                    'context': context,
                    'match_text': text[pos:pos + len(search_term)]
                })

                start = pos + 1

        return matches

    except Exception as e:
        st.error(f"Error searching text in PDF: {e}")
        return []
