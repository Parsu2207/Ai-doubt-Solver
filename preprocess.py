# preprocess.py
import re
from typing import Optional

# Lazy imports and downloads
_nltk_initialized = False
_stop_words = None
_lemmatizer = None

def _initialize_nltk():
    """Initialize NLTK resources lazily"""
    global _nltk_initialized, _stop_words, _lemmatizer
    
    if _nltk_initialized:
        return
    
    import nltk
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    
    # Download required data quietly
    required_packages = [
        'punkt',
        'punkt_tab',
        'stopwords',
        'wordnet',
        'averaged_perceptron_tagger',
        'averaged_perceptron_tagger_eng',
        'omw-1.4'
    ]
    
    for package in required_packages:
        try:
            nltk.data.find(f'tokenizers/{package}')
        except LookupError:
            try:
                nltk.download(package, quiet=True)
            except:
                pass  # Continue even if download fails
    
    try:
        _stop_words = set(stopwords.words('english'))
        _lemmatizer = WordNetLemmatizer()
        _nltk_initialized = True
    except Exception as e:
        print(f"Warning: NLTK initialization failed: {e}")
        # Fallback to basic processing
        _stop_words = set()
        _lemmatizer = None
        _nltk_initialized = True


def get_wordnet_pos(tag: str) -> str:
    """Convert Penn Treebank POS tag to WordNet POS tag"""
    try:
        from nltk.corpus import wordnet
        
        if tag.startswith('J'):
            return wordnet.ADJ
        elif tag.startswith('V'):
            return wordnet.VERB
        elif tag.startswith('N'):
            return wordnet.NOUN
        elif tag.startswith('R'):
            return wordnet.ADV
        else:
            return wordnet.NOUN
    except:
        return 'n'  # Default to noun


def preprocess_text(text: str, full_nltk: bool = False) -> str:
    """
    Preprocess text with options for different levels of processing
    
    Args:
        text: Input text to preprocess
        full_nltk: If True, use full NLTK processing (slower but better)
                  If False, use simple preprocessing (faster)
    
    Returns:
        Preprocessed text
    """
    if not text or len(text.strip()) < 3:
        return ""
    
    # Basic cleaning - always performed
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Remove special characters but keep sentence structure
    text = re.sub(r'[^\w\s.!?,-]', ' ', text)
    
    # If not using full NLTK processing, return cleaned text
    if not full_nltk:
        # Simple tokenization and lowercasing
        text = text.lower()
        
        # Remove common stop words manually (basic set)
        basic_stopwords = {
            'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or',
            'but', 'in', 'with', 'to', 'for', 'of', 'as', 'by', 'this', 'that'
        }
        
        words = text.split()
        filtered_words = [w for w in words if w not in basic_stopwords and len(w) > 2]
        
        return ' '.join(filtered_words)
    
    # Full NLTK processing (if requested)
    try:
        _initialize_nltk()
        
        from nltk.tokenize import word_tokenize
        from nltk import pos_tag
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special chars/numbers
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        
        # Tokenization
        try:
            tokens = word_tokenize(text)
        except:
            # Fallback to simple split if tokenization fails
            tokens = text.split()
        
        # Remove stopwords
        if _stop_words:
            filtered_tokens = [w for w in tokens if w not in _stop_words and len(w) > 2]
        else:
            filtered_tokens = [w for w in tokens if len(w) > 2]
        
        # POS tagging and Lemmatization
        if _lemmatizer:
            try:
                pos_tags = pos_tag(filtered_tokens)
                lemmatized = [
                    _lemmatizer.lemmatize(word, get_wordnet_pos(tag))
                    for word, tag in pos_tags
                ]
                return ' '.join(lemmatized)
            except:
                return ' '.join(filtered_tokens)
        else:
            return ' '.join(filtered_tokens)
            
    except Exception as e:
        print(f"Warning: Full preprocessing failed, using basic cleaning: {e}")
        # Fallback to basic processing
        return preprocess_text(text, full_nltk=False)


def simple_clean(text: str) -> str:
    """
    Simple, fast text cleaning without NLTK
    Useful for quick processing
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Keep sentence structure for better QA
    text = re.sub(r'[^\w\s.!?,;:-]', ' ', text)
    
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()


def get_sentences(text: str) -> list:
    """
    Split text into sentences
    More reliable than simple split on periods
    """
    # Handle common abbreviations
    text = re.sub(r'\bDr\.', 'Dr', text)
    text = re.sub(r'\bMr\.', 'Mr', text)
    text = re.sub(r'\bMrs\.', 'Mrs', text)
    text = re.sub(r'\bMs\.', 'Ms', text)
    
    # Split on sentence boundaries
    sentences = re.split(r'[.!?]+', text)
    
    # Clean and filter
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
    
    return sentences