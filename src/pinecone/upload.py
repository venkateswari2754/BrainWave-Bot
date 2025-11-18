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
from datetime import datetime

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


def get_embedding(text: str, max_retries: int = 3) -> List[float]:
    """
    Generate embedding for text using OpenAI API with retry logic.
    
    Args:
        text: Text to embed
        max_retries: Maximum number of retries
        
    Returns:
        Embedding vector or None if failed
    """
    import time
    
    for attempt in range(max_retries):
        try:
            response = openai_client.embeddings.create(
                model="text-embedding-3-small",
                input=text,
                encoding_format="float"
            )
            return response.data[0].embedding
        except Exception as e:
            error_str = str(e).lower()
            
            # Check if retryable error
            if "rate" in error_str or "timeout" in error_str:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    print(f"⚠️  Embedding attempt {attempt + 1} failed, retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue
            
            print(f"❌ Embedding error (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt == max_retries - 1:
                print("❌ Failed to generate embedding after all retries")
                return None
    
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


def upload_documents(documents: Dict[str, List[Dict]], max_retries: int = 3) -> bool:
    """
    Upload documents to Pinecone with embeddings and comprehensive error handling.
    
    Args:
        documents: Dictionary with namespace keys and document lists
        max_retries: Maximum retry attempts for failed uploads
        
    Returns:
        bool: True if upload successful
    """
    total_uploaded = 0
    total_failed = 0
    
    try:
        # Verify Pinecone connection
        print("🔗 Verifying Pinecone connection...")
        try:
            index = pc.Index(PINECONE_INDEX_NAME)
            print("✅ Pinecone connection successful")
        except Exception as e:
            print(f"❌ Failed to connect to Pinecone: {e}")
            return False
        
        for namespace, docs in documents.items():
            print(f"\n📤 Uploading to namespace: {namespace}")
            
            vectors_to_upload = []
            namespace_failed = 0
            
            for i, doc in enumerate(docs):
                content = doc.get("content", "")
                if not content:
                    print(f"⚠️  Skipping document {i}: empty content")
                    namespace_failed += 1
                    continue
                
                # Generate embedding with retry
                embedding = get_embedding(content, max_retries=max_retries)
                if not embedding:
                    print(f"⚠️  Failed to embed document {i}: {doc.get('source', 'unknown')}")
                    namespace_failed += 1
                    total_failed += 1
                    continue
                
                # Prepare vector
                vector_id = f"{namespace}-{i}-{int(time.time())}"
                metadata = {
                    "namespace": namespace,
                    "source": doc.get("source", "unknown"),
                    "category": doc.get("category", "general"),
                    "content": content[:500],  # Store first 500 chars for reference
                    "uploaded_at": datetime.now().isoformat()
                }
                
                vectors_to_upload.append((vector_id, embedding, metadata))
            
            # Upload in batches with error handling
            if vectors_to_upload:
                try:
                    index.upsert(vectors=vectors_to_upload, namespace=namespace)
                    total_uploaded += len(vectors_to_upload)
                    print(f"✅ Successfully uploaded {len(vectors_to_upload)} documents to {namespace}")
                except Exception as e:
                    print(f"❌ Error uploading to Pinecone: {e}")
                    namespace_failed += len(vectors_to_upload)
                    total_failed += len(vectors_to_upload)
            
            if namespace_failed > 0:
                print(f"⚠️  {namespace_failed} documents failed to upload for {namespace}")
        
        # Summary
        print(f"\n{'='*50}")
        print(f"📊 UPLOAD SUMMARY")
        print(f"{'='*50}")
        print(f"✅ Successfully uploaded: {total_uploaded}")
        print(f"❌ Failed uploads:        {total_failed}")
        print(f"📈 Total processed:       {total_uploaded + total_failed}")
        
        if total_uploaded > 0:
            print(f"\n🎉 Upload completed successfully!")
            return True
        else:
            print(f"\n❌ No documents were uploaded. Check errors above.")
            return False
        
    except Exception as e:
        print(f"\n❌ Critical error during upload: {e}")
        import traceback
        traceback.print_exc()
        return False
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
