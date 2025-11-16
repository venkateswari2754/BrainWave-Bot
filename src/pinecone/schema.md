# Pinecone Vector Schema

## Overview
This document describes the vector setup and schema for storing healthcare documents in Pinecone.

## Vector Dimensions
- **Dimension**: 1536 (OpenAI embedding dimension)
- **Metric**: Cosine similarity

## Metadata Schema
```json
{
  "document_id": "unique_identifier",
  "document_type": "medical_record | research_paper | guideline",
  "source": "source_name",
  "created_date": "YYYY-MM-DD",
  "keywords": ["keyword1", "keyword2"],
  "category": "category_name"
}
```

## Index Configuration
- **Index Name**: `brainwave-bot-healthcare`
- **Namespace**: `healthcare-docs`

## Document Processing
1. Extract text from source documents
2. Split into chunks (max 1000 tokens)
3. Generate embeddings using OpenAI API
4. Upload vectors with metadata to Pinecone

## Usage Instructions
See `upload.py` for implementation details.
