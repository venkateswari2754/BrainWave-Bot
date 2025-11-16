# Document Chunking and Preprocessing Utilities
# Provides helpers for splitting documents into manageable chunks for embeddings

from typing import List, Optional
import re


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 100,
    split_by: str = "sentences"
) -> List[str]:
    """
    Split text into overlapping chunks with multiple strategies.
    
    Args:
        text: The text to chunk
        chunk_size: Maximum size of each chunk in characters
        overlap: Number of characters to overlap between chunks
        split_by: Strategy - 'sentences', 'paragraphs', or 'chars'
        
    Returns:
        List of text chunks
    """
    if split_by == "sentences":
        return _chunk_by_sentences(text, chunk_size, overlap)
    elif split_by == "paragraphs":
        return _chunk_by_paragraphs(text, chunk_size, overlap)
    else:
        return _chunk_by_characters(text, chunk_size, overlap)


def _chunk_by_characters(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
    """Split text into character-based chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start = end - overlap
    return [c for c in chunks if c.strip()]


def _chunk_by_sentences(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
    """Split text into sentence-based chunks."""
    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    chunks = []
    current_chunk = ""
    overlap_sentences = []
    
    for sentence in sentences:
        if len(current_chunk) + len(sentence) < chunk_size:
            current_chunk += " " + sentence
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            # Create overlap
            if len(overlap_sentences) < 2:
                overlap_sentences.append(sentence)
            else:
                overlap_sentences.pop(0)
                overlap_sentences.append(sentence)
            current_chunk = " ".join(overlap_sentences) + " " + sentence
    
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return [c for c in chunks if c.strip()]


def _chunk_by_paragraphs(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
    """Split text into paragraph-based chunks."""
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    
    chunks = []
    current_chunk = ""
    
    for para in paragraphs:
        if len(current_chunk) + len(para) < chunk_size:
            current_chunk += "\n\n" + para if current_chunk else para
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = para
    
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks


def preprocess_document(content: str) -> str:
    """
    Clean and preprocess document content.
    
    Features:
    - Remove extra whitespace
    - Remove special characters
    - Normalize line breaks
    - Remove HTML tags
    
    Args:
        content: Raw document content
        
    Returns:
        Preprocessed content
    """
    # Remove HTML tags
    content = re.sub(r'<[^>]+>', '', content)
    
    # Remove URLs
    content = re.sub(r'https?://\S+', '', content)
    
    # Remove email addresses
    content = re.sub(r'\S+@\S+', '', content)
    
    # Normalize whitespace
    content = ' '.join(content.split())
    
    # Clean up multiple punctuation
    content = re.sub(r'[.!?]{2,}', '.', content)
    
    return content


def extract_metadata(content: str) -> dict:
    """
    Extract metadata from document content.
    
    Args:
        content: Document content
        
    Returns:
        Dictionary with metadata
    """
    return {
        "word_count": len(content.split()),
        "char_count": len(content),
        "sentence_count": len(re.split(r'[.!?]', content)),
        "has_numbers": bool(re.search(r'\d', content)),
        "language": "english"  # Simplified detection
    }


def validate_chunk(chunk: str, min_length: int = 50) -> bool:
    """
    Validate if chunk meets minimum quality requirements.
    
    Args:
        chunk: Text chunk to validate
        min_length: Minimum character length
        
    Returns:
        bool: True if chunk is valid
    """
    if len(chunk) < min_length:
        return False
    if chunk.count(' ') < 3:  # At least 3 words
        return False
    return True


def process_documents(
    documents: List[str],
    chunk_size: int = 1000,
    overlap: int = 100,
    clean: bool = True
) -> List[dict]:
    """
    Process multiple documents and return chunks with metadata.
    
    Args:
        documents: List of document contents
        chunk_size: Maximum chunk size
        overlap: Overlap between chunks
        clean: Whether to preprocess content
        
    Returns:
        List of processed chunks with metadata
    """
    processed_chunks = []
    
    for doc_idx, doc in enumerate(documents):
        # Preprocess if requested
        if clean:
            doc = preprocess_document(doc)
        
        # Extract metadata
        metadata = extract_metadata(doc)
        
        # Create chunks
        chunks = chunk_text(doc, chunk_size, overlap)
        
        # Validate and store chunks
        for chunk_idx, chunk in enumerate(chunks):
            if validate_chunk(chunk):
                processed_chunks.append({
                    "content": chunk,
                    "metadata": {
                        **metadata,
                        "doc_index": doc_idx,
                        "chunk_index": chunk_idx,
                        "chunk_length": len(chunk)
                    }
                })
    
    return processed_chunks


if __name__ == "__main__":
    # Example usage
    sample_text = """
    The quick brown fox jumps over the lazy dog.
    This is a sample document for testing chunking.
    We can split this into smaller pieces for processing.
    Each chunk should be meaningful and contain enough context.
    """
    
    print("Document Splitter Utility")
    print("\n📄 Original text:")
    print(sample_text)
    
    print("\n✂️  Character-based chunks:")
    chunks = chunk_text(sample_text, chunk_size=100, split_by="chars")
    for i, chunk in enumerate(chunks, 1):
        print(f"Chunk {i}: {chunk[:50]}...")
    
    print("\n✂️  Sentence-based chunks:")
    chunks = chunk_text(sample_text, chunk_size=150, split_by="sentences")
    for i, chunk in enumerate(chunks, 1):
        print(f"Chunk {i}: {chunk}")
