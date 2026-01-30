# utils_advanced.py - Advanced utilities
import io
import re
from typing import Union, BinaryIO, List

def extract_text(file_input: Union[BinaryIO, str]) -> str:
    """
    Extract and clean text from uploaded files
    Enhanced version with better preprocessing
    """
    text = ""
    
    try:
        if hasattr(file_input, 'name'):
            filename = file_input.name
        else:
            filename = str(file_input)
        
        ext = filename.lower().split('.')[-1] if '.' in filename else ''
        
        if ext == 'pdf':
            text = _extract_from_pdf(file_input)
        elif ext == 'txt':
            text = _extract_from_txt(file_input)
        elif ext == 'docx':
            text = _extract_from_docx(file_input)
        else:
            return f"Error: Unsupported file format '.{ext}'. Please use PDF, TXT, or DOCX."
        
        if not text or not text.strip():
            return "Error: No text could be extracted from the file."
        
        # Advanced cleaning
        cleaned_text = advanced_clean_text(text)
        
        if len(cleaned_text) < 10:
            return "Error: Extracted text is too short."
        
        return cleaned_text
        
    except Exception as e:
        return f"Error: Failed to process file - {str(e)}"


def _extract_from_pdf(file_input: Union[BinaryIO, str]) -> str:
    """Extract text from PDF with better formatting"""
    try:
        import fitz
        
        if hasattr(file_input, 'read'):
            pdf_bytes = file_input.read()
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        else:
            doc = fitz.open(file_input)
        
        text_parts = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            
            # Clean page breaks and extra whitespace
            text = re.sub(r'\n{3,}', '\n\n', text)
            text_parts.append(text)
        
        doc.close()
        return '\n\n'.join(text_parts)
        
    except ImportError:
        raise Exception("PyMuPDF not installed. Install with: pip install pymupdf")
    except Exception as e:
        raise Exception(f"PDF extraction failed: {str(e)}")


def _extract_from_txt(file_input: Union[BinaryIO, str]) -> str:
    """Extract text from TXT file"""
    try:
        if hasattr(file_input, 'read'):
            content = file_input.read()
            if isinstance(content, bytes):
                try:
                    text = content.decode('utf-8')
                except UnicodeDecodeError:
                    text = content.decode('latin-1', errors='ignore')
            else:
                text = content
        else:
            with open(file_input, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
        
        return text
        
    except Exception as e:
        raise Exception(f"TXT extraction failed: {str(e)}")


def _extract_from_docx(file_input: Union[BinaryIO, str]) -> str:
    """Extract text from DOCX with better structure preservation"""
    try:
        import docx
        
        if hasattr(file_input, 'read'):
            doc = docx.Document(io.BytesIO(file_input.read()))
        else:
            doc = docx.Document(file_input)
        
        text_parts = []
        
        # Extract paragraphs with style information
        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if text:
                # Add extra line break for headings
                if paragraph.style.name.startswith('Heading'):
                    text_parts.append(f"\n{text}\n")
                else:
                    text_parts.append(text)
        
        # Extract tables
        for table in doc.tables:
            for row in table.rows:
                row_text = ' | '.join(cell.text.strip() for cell in row.cells)
                if row_text.strip():
                    text_parts.append(row_text)
        
        return '\n'.join(text_parts)
        
    except ImportError:
        raise Exception("python-docx not installed. Install with: pip install python-docx")
    except Exception as e:
        raise Exception(f"DOCX extraction failed: {str(e)}")


def advanced_clean_text(text: str) -> str:
    """
    Advanced text cleaning for better AI processing
    """
    if not text:
        return ""
    
    # Remove excessive whitespace while preserving structure
    text = re.sub(r' +', ' ', text)  # Multiple spaces to single
    text = re.sub(r'\n{4,}', '\n\n\n', text)  # Limit consecutive newlines
    
    # Fix common OCR/PDF issues
    text = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', text)  # Fix hyphenated words split across lines
    text = re.sub(r'([.!?])\s*\n\s*([A-Z])', r'\1 \2', text)  # Fix sentence breaks
    
    # Remove page numbers and headers/footers (common patterns)
    text = re.sub(r'\n\s*\d+\s*\n', '\n', text)  # Standalone page numbers
    text = re.sub(r'\n\s*Page \d+.*?\n', '\n', text, flags=re.IGNORECASE)
    
    # Clean up special characters but keep important punctuation
    text = re.sub(r'[^\w\s.,!?;:()\-\'\"\\\/\n]', ' ', text)
    
    # Remove URLs and email addresses
    text = re.sub(r'http[s]?://\S+', '', text)
    text = re.sub(r'\S+@\S+', '', text)
    
    # Final cleanup
    text = re.sub(r' +', ' ', text)
    text = text.strip()
    
    return text


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """
    Split text into overlapping chunks for better context preservation
    
    Args:
        text: Input text to chunk
        chunk_size: Target size of each chunk in characters
        overlap: Number of overlapping characters between chunks
    
    Returns:
        List of text chunks
    """
    if not text:
        return []
    
    # Try to split on sentence boundaries for more coherent chunks
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    current_chunk = []
    current_length = 0
    
    for sentence in sentences:
        sentence_length = len(sentence)
        
        if current_length + sentence_length > chunk_size and current_chunk:
            # Save current chunk
            chunk_text = ' '.join(current_chunk)
            chunks.append(chunk_text)
            
            # Start new chunk with overlap
            # Keep last few sentences for context
            overlap_sentences = []
            overlap_length = 0
            for s in reversed(current_chunk):
                if overlap_length + len(s) < overlap:
                    overlap_sentences.insert(0, s)
                    overlap_length += len(s)
                else:
                    break
            
            current_chunk = overlap_sentences
            current_length = overlap_length
        
        current_chunk.append(sentence)
        current_length += sentence_length
    
    # Add remaining chunk
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks


def extract_section_headers(text: str) -> List[str]:
    """
    Extract section headers from text
    Useful for navigation and understanding document structure
    """
    headers = []
    
    # Pattern 1: Lines that are short and end with newline (likely headers)
    for line in text.split('\n'):
        line = line.strip()
        if 3 < len(line) < 60 and not line.endswith(('.', ',', ';')):
            # Check if mostly capitalized or title case
            words = line.split()
            if len(words) > 0:
                capital_ratio = sum(1 for w in words if w[0].isupper()) / len(words)
                if capital_ratio > 0.6:
                    headers.append(line)
    
    # Pattern 2: Numbered sections (1. Introduction, 2.1 Methods, etc.)
    numbered_headers = re.findall(r'^\s*\d+(?:\.\d+)*\.?\s+([A-Z][\w\s]+?)(?:\n|$)', text, re.MULTILINE)
    headers.extend(numbered_headers)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_headers = []
    for h in headers:
        if h not in seen:
            seen.add(h)
            unique_headers.append(h)
    
    return unique_headers


def estimate_reading_time(text: str, words_per_minute: int = 200) -> int:
    """
    Estimate reading time in minutes
    """
    word_count = len(text.split())
    minutes = word_count / words_per_minute
    return max(1, round(minutes))


def get_text_statistics(text: str) -> dict:
    """
    Get detailed statistics about the text
    """
    words = text.split()
    sentences = re.split(r'[.!?]+', text)
    sentences = [s for s in sentences if s.strip()]
    
    return {
        'characters': len(text),
        'words': len(words),
        'sentences': len(sentences),
        'paragraphs': len(re.split(r'\n\n+', text)),
        'avg_word_length': sum(len(w) for w in words) / len(words) if words else 0,
        'avg_sentence_length': len(words) / len(sentences) if sentences else 0,
        'reading_time_minutes': estimate_reading_time(text)
    }


def extract_keywords(text: str, top_n: int = 20) -> List[tuple]:
    """
    Extract most frequent keywords from text
    Returns list of (word, frequency) tuples
    """
    # Clean and lowercase
    text_clean = re.sub(r'[^\w\s]', ' ', text.lower())
    words = text_clean.split()
    
    # Remove common stop words
    stop_words = {
        'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or', 'but',
        'in', 'with', 'to', 'for', 'of', 'as', 'by', 'this', 'that', 'these',
        'those', 'be', 'are', 'was', 'were', 'been', 'have', 'has', 'had',
        'it', 'its', 'can', 'will', 'would', 'should', 'could', 'may', 'might'
    }
    
    # Count words (min length 4 to avoid noise)
    word_freq = {}
    for word in words:
        if len(word) > 3 and word not in stop_words:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    return sorted_words[:top_n]


def highlight_text(text: str, keywords: List[str]) -> str:
    """
    Highlight keywords in text (for display purposes)
    """
    for keyword in keywords:
        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        text = pattern.sub(f"**{keyword}**", text)
    
    return text


def semantic_chunk(text: str, max_chunk_size: int = 1000) -> List[dict]:
    """
    Create semantic chunks with metadata
    Returns list of dicts with chunk text and metadata
    """
    chunks = chunk_text(text, chunk_size=max_chunk_size)
    
    result = []
    for i, chunk in enumerate(chunks):
        stats = get_text_statistics(chunk)
        keywords = extract_keywords(chunk, top_n=5)
        
        result.append({
            'id': i,
            'text': chunk,
            'word_count': stats['words'],
            'keywords': [kw[0] for kw in keywords],
            'position': 'start' if i == 0 else 'end' if i == len(chunks) - 1 else 'middle'
        })
    
    return result