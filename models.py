# models.py - Advanced AI Models
import re
import json
from typing import List, Dict, Tuple, Optional
import requests

def answer_question_ai(
    content: str,
    question: str,
    api_key: str,
    chunks: List[str]
) -> Tuple[str, int, List[str]]:
    """
    Answer questions using Claude AI for better accuracy
    Returns: (answer, confidence_score, relevant_sources)
    """
    # Find most relevant chunks
    relevant_chunks = find_relevant_chunks(question, chunks, top_k=3)
    context = "\n\n".join(relevant_chunks)
    
    # Prepare prompt for Claude
    prompt = f"""Based on the following context from a study document, please answer the question accurately and comprehensively.

Context:
{context[:40000]}  # Limit context length

Question: {question}

Please provide:
1. A clear, accurate answer
2. Reference specific information from the context
3. If the context doesn't contain enough information, say so clearly

Answer:"""

    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 1000,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            answer = result['content'][0]['text']
            confidence = calculate_confidence(answer, relevant_chunks)
            return answer, confidence, relevant_chunks
        else:
            return f"API Error: {response.status_code}", 0, []
            
    except Exception as e:
        return f"Error calling AI: {str(e)}", 0, []


def generate_notes_ai(
    content: str,
    api_key: str,
    style: str = "Bullet Points",
    length: str = "Medium"
) -> str:
    """
    Generate study notes using Claude AI
    """
    # Adjust parameters based on style and length
    style_instructions = {
        "Bullet Points": "Use clear bullet points with main ideas and supporting details",
        "Detailed Summary": "Write a comprehensive narrative summary with paragraphs",
        "Outline Format": "Create a hierarchical outline with main topics and subtopics",
        "Cornell Notes": "Format as Cornell notes with cue column, notes, and summary"
    }
    
    length_tokens = {
        "Brief": 500,
        "Medium": 1000,
        "Comprehensive": 2000
    }
    
    prompt = f"""Please create study notes from the following document content.

Style: {style_instructions[style]}
Length: {length}

Content:
{content[:8000]}  # Limit input

Create organized, clear notes that capture:
- Main concepts and ideas
- Key definitions and terminology
- Important details and examples
- Relationships between concepts

Notes:"""

    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": length_tokens[length],
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['content'][0]['text']
        else:
            return f"API Error: {response.status_code}"
            
    except Exception as e:
        return f"Error generating notes: {str(e)}"


def generate_flashcards(
    content: str,
    api_key: str,
    num_cards: int = 10
) -> List[Dict[str, str]]:
    """
    Generate flashcards using AI
    """
    prompt = f"""Create {num_cards} flashcards from this study material. Each flashcard should have:
- A clear question or term on the front
- A concise answer or definition on the back
- An optional brief explanation

Content:
{content[:6000]}

Return as JSON array with format:
[
  {{"question": "...", "answer": "...", "explanation": "..."}},
  ...
]

Flashcards:"""

    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 2000,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            text = result['content'][0]['text']
            
            # Extract JSON from response
            json_match = re.search(r'\[.*\]', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return []
        else:
            return []
            
    except Exception as e:
        print(f"Error generating flashcards: {e}")
        return []


def generate_study_guide(
    content: str,
    api_key: str
) -> str:
    """
    Generate comprehensive study guide
    """
    prompt = f"""Create a comprehensive study guide from this material with the following sections:

1. **Overview** - Brief introduction to the topic
2. **Key Concepts** - Main ideas and theories
3. **Important Terms** - Definitions of key terminology
4. **Detailed Breakdown** - Section-by-section summary
5. **Practice Questions** - Questions to test understanding
6. **Study Tips** - How to approach learning this material

Content:
{content[:8000]}

Study Guide:"""

    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 3000,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['content'][0]['text']
        else:
            return f"API Error: {response.status_code}"
            
    except Exception as e:
        return f"Error generating study guide: {str(e)}"


def create_quiz_questions(
    content: str,
    api_key: str,
    num_questions: int = 5,
    question_type: str = "Mixed"
) -> List[Dict]:
    """
    Generate quiz questions
    """
    type_instruction = {
        "Multiple Choice": "Create multiple choice questions with 4 options each",
        "True/False": "Create true/false questions",
        "Short Answer": "Create short answer questions",
        "Mixed": "Create a mix of multiple choice, true/false, and short answer questions"
    }
    
    prompt = f"""Create {num_questions} quiz questions to test understanding of this material.

Type: {type_instruction[question_type]}

For each question provide:
- The question text
- The correct answer
- A brief explanation of why the answer is correct
- For multiple choice: 4 options (A, B, C, D)

Content:
{content[:6000]}

Return as JSON array:
[
  {{
    "type": "multiple_choice",
    "question": "...",
    "options": ["A: ...", "B: ...", "C: ...", "D: ..."],
    "answer": "A: ...",
    "explanation": "..."
  }},
  ...
]

Questions:"""

    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 2000,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            text = result['content'][0]['text']
            
            # Extract JSON
            json_match = re.search(r'\[.*\]', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return []
        else:
            return []
            
    except Exception as e:
        print(f"Error generating quiz: {e}")
        return []


# Fallback basic methods (without AI)

def answer_question_basic(context: str, question: str) -> str:
    """Basic QA without AI"""
    question_lower = question.lower()
    question_words = set(re.findall(r'\b\w+\b', question_lower))
    
    # Remove stop words
    stop_words = {'what', 'is', 'are', 'how', 'why', 'when', 'where', 'who', 'which'}
    keywords = question_words - stop_words
    
    sentences = re.split(r'[.!?]+', context)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    
    # Score sentences
    scored = []
    for sent in sentences:
        sent_lower = sent.lower()
        score = sum(1 for kw in keywords if kw in sent_lower)
        if score > 0:
            scored.append((sent, score))
    
    scored.sort(key=lambda x: x[1], reverse=True)
    
    if scored:
        # Get top 2 sentences for context
        top_sentences = [s[0] for s in scored[:2]]
        return ' '.join(top_sentences)
    
    return "No relevant information found. Try rephrasing your question."


def generate_notes_basic(text: str, max_notes: int = 10) -> str:
    """Basic note generation without AI"""
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 30]
    
    # Score sentences
    important_keywords = [
        'important', 'key', 'main', 'essential', 'fundamental',
        'definition', 'concept', 'principle', 'method', 'approach'
    ]
    
    scored = []
    for sent in sentences:
        sent_lower = sent.lower()
        score = 0
        
        # Length heuristic
        if 40 < len(sent) < 200:
            score += 2
        
        # Keyword matching
        score += sum(2 for kw in important_keywords if kw in sent_lower)
        
        # Position (earlier = more important)
        position = sentences.index(sent)
        if position < len(sentences) * 0.3:
            score += 1
        
        scored.append((sent, score))
    
    scored.sort(key=lambda x: x[1], reverse=True)
    top_notes = scored[:max_notes]
    
    # Re-sort by original order
    top_notes = sorted(top_notes, key=lambda x: sentences.index(x[0]))
    
    notes = []
    for i, (sent, _) in enumerate(top_notes, 1):
        clean = sent[:150] + "..." if len(sent) > 150 else sent
        notes.append(f"• {clean}")
    
    return "\n\n".join(notes) if notes else "Could not generate notes."


# Helper functions

def find_relevant_chunks(query: str, chunks: List[str], top_k: int = 3) -> List[str]:
    """Find most relevant text chunks for a query using keyword matching"""
    query_words = set(re.findall(r'\b\w+\b', query.lower()))
    
    # Remove common words
    stop_words = {'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or', 'but', 'in', 'with', 'to'}
    query_words = query_words - stop_words
    
    scored_chunks = []
    for chunk in chunks:
        chunk_lower = chunk.lower()
        chunk_words = set(re.findall(r'\b\w+\b', chunk_lower))
        
        # Calculate overlap
        overlap = len(query_words & chunk_words)
        
        # Boost score if query words appear multiple times
        for word in query_words:
            overlap += chunk_lower.count(word) - 1
        
        if overlap > 0:
            scored_chunks.append((chunk, overlap))
    
    scored_chunks.sort(key=lambda x: x[1], reverse=True)
    return [chunk for chunk, _ in scored_chunks[:top_k]]


def calculate_confidence(answer: str, sources: List[str]) -> int:
    """Calculate confidence score for an answer"""
    # Simple heuristic based on answer length and source overlap
    if "don't have enough information" in answer.lower() or "cannot answer" in answer.lower():
        return 30
    
    if len(answer) < 50:
        return 50
    elif len(answer) < 150:
        return 70
    else:
        return 90


def extract_key_concepts(content: str, api_key: str) -> List[str]:
    """Extract key concepts from content using AI"""
    prompt = f"""Extract the key concepts, terms, and ideas from this text. List them as bullet points.

Content:
{content[:5000]}

Key Concepts:"""

    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 500,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            text = result['content'][0]['text']
            # Extract concepts from bullet points
            concepts = re.findall(r'[•\-\*]\s*(.+)', text)
            return concepts
        else:
            return []
            
    except Exception as e:
        print(f"Error extracting concepts: {e}")
        return []