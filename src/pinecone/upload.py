"""
Pinecone Document Upload Script
This script uploads documents to Pinecone vector database with OpenAI embeddings.

Features:
- Reads documents from sample-data folder
- Generates embeddings using OpenAI API
- Uploads vectors to Pinecone with metadata
- Supports multiple namespaces (studenthandbook, recipes, onboarding)
"""

import os
import json
import sys
from typing import List, Dict
from pathlib import Path
import time

try:
    from pinecone import Pinecone
    from openai import OpenAI
    from dotenv import load_dotenv
except ImportError:
    print("Error: Required packages not installed. Run: pip install -r requirements.txt")
    sys.exit(1)

# Load environment variables
load_dotenv()

# Initialize clients
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "brainwave-bot")

if not OPENAI_API_KEY or not PINECONE_API_KEY:
    print("❌ Error: Missing API keys. Set OPENAI_API_KEY and PINECONE_API_KEY in .env")
    sys.exit(1)

openai_client = OpenAI(api_key=OPENAI_API_KEY)
pc = Pinecone(api_key=PINECONE_API_KEY)


def get_embedding(text: str) -> List[float]:
    """Generate embedding for text using OpenAI API."""
    try:
        response = openai_client.embeddings.create(
            model="text-embedding-3-small",
            input=text,
            encoding_format="float"
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"❌ Embedding error: {e}")
        return None


def read_documents(folder: str = "sample-data") -> Dict[str, List[Dict]]:
    """
    Read documents from folder organized by namespace.
    
    Expected folder structure:
    sample-data/
    ├── studenthandbook/
    │   └── *.txt or *.json
    ├── recipes/
    │   └── *.txt or *.json
    └── onboarding/
        └── *.txt or *.json
    """
    documents = {}
    sample_data_path = Path(__file__).parent / folder
    
    if not sample_data_path.exists():
        print(f"⚠️  Warning: {folder} folder not found. Creating sample data...")
        return get_sample_documents()
    
    for namespace_dir in sample_data_path.iterdir():
        if namespace_dir.is_dir():
            namespace = namespace_dir.name
            documents[namespace] = []
            
            for file_path in namespace_dir.glob("*"):
                if file_path.suffix in [".txt", ".json"]:
                    try:
                        if file_path.suffix == ".json":
                            with open(file_path, "r") as f:
                                content = json.load(f)
                                if isinstance(content, dict):
                                    documents[namespace].append(content)
                        else:
                            with open(file_path, "r") as f:
                                documents[namespace].append({
                                    "content": f.read(),
                                    "source": file_path.name
                                })
                    except Exception as e:
                        print(f"⚠️  Error reading {file_path}: {e}")
    
    return documents


def get_sample_documents() -> Dict[str, List[Dict]]:
    """Return sample documents for testing."""
    return {
        "studenthandbook": [
            {
                "content": "Attendance Policy: Students must maintain 75% attendance throughout the semester.",
                "source": "attendance.txt",
                "category": "policies"
            },
            {
                "content": "Academic Calendar: Spring semester runs from January to May.",
                "source": "calendar.txt",
                "category": "calendar"
            }
        ],
        "recipes": [
            {
                "content": "Paneer Recipe: Mix paneer with spices, fry until golden. Serve with naan.",
                "source": "paneer.txt",
                "category": "vegetarian"
            },
            {
                "content": "Chicken Tikka: Marinate chicken in yogurt and spices, grill for 15 minutes.",
                "source": "tikka.txt",
                "category": "non-vegetarian"
            }
        ],
        "onboarding": [
            {
                "content": "Welcome to the team! Your first day includes office tour and IT setup.",
                "source": "day1.txt",
                "category": "welcome"
            },
            {
                "content": "Benefits Overview: Health insurance, 401k, and 15 PTO days annually.",
                "source": "benefits.txt",
                "category": "benefits"
            }
        ]
    }


def upload_documents(documents: Dict[str, List[Dict]]) -> bool:
    """
    Upload documents to Pinecone with embeddings.
    
    Args:
        documents: Dictionary with namespace keys and document lists
        
    Returns:
        bool: True if upload successful
    """
    try:
        # Get or create index
        index = pc.Index(PINECONE_INDEX_NAME)
        
        total_uploaded = 0
        
        for namespace, docs in documents.items():
            print(f"\n📤 Uploading to namespace: {namespace}")
            
            vectors_to_upload = []
            
            for i, doc in enumerate(docs):
                content = doc.get("content", "")
                if not content:
                    continue
                
                # Generate embedding
                embedding = get_embedding(content)
                if not embedding:
                    continue
                
                # Prepare vector
                vector_id = f"{namespace}-{i}-{int(time.time())}"
                metadata = {
                    "namespace": namespace,
                    "source": doc.get("source", "unknown"),
                    "category": doc.get("category", "general"),
                    "content": content[:500]  # Store first 500 chars for reference
                }
                
                vectors_to_upload.append((vector_id, embedding, metadata))
            
            # Upload in batches
            if vectors_to_upload:
                index.upsert(vectors=vectors_to_upload, namespace=namespace)
                total_uploaded += len(vectors_to_upload)
                print(f"✅ Uploaded {len(vectors_to_upload)} documents to {namespace}")
        
        print(f"\n🎉 Total documents uploaded: {total_uploaded}")
        return True
        
    except Exception as e:
        print(f"❌ Upload error: {e}")
        return False


def main():
    """Main execution function."""
    print("=" * 50)
    print("🚀 Pinecone Document Upload Tool")
    print("=" * 50)
    
    # Read documents
    print("\n📖 Reading documents...")
    documents = read_documents()
    
    if not documents:
        print("❌ No documents found.")
        return False
    
    # Display summary
    print("\n📊 Document Summary:")
    for namespace, docs in documents.items():
        print(f"  - {namespace}: {len(docs)} documents")
    
    # Confirm upload
    response = input("\n🤔 Proceed with upload? (y/n): ").strip().lower()
    if response != "y":
        print("❌ Upload cancelled.")
        return False
    
    # Upload documents
    print("\n⏳ Uploading documents...")
    success = upload_documents(documents)
    
    if success:
        print("\n✨ Upload complete!")
    else:
        print("\n❌ Upload failed.")
    
    return success


if __name__ == "__main__":
    main()
