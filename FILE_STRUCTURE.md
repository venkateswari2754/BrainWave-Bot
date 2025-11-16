# 📁 BrainWave Bot - Complete File Structure

## Root Level Files

### Documentation
- **README.md** - Main project documentation with architecture, features, and setup
- **SETUP.md** - Comprehensive setup guide with step-by-step instructions
- **QUICKSTART.md** - 5-minute quick start guide
- **PROJECT_STATUS.md** - Project completion status and summary

### Configuration
- **.env.example** - Template for environment variables (copy to .env and fill in keys)
- **config.json** - Project configuration including API settings, namespaces, and features
- **requirements.txt** - Python dependencies for the project

### Project Files
- **.gitignore** - Git ignore rules for common artifacts
- **LICENSE** - MIT License

---

## Directory Structure

### 📂 `src/` - Source Code

#### `workflow/`
- **brainwave-bot.json** - Complete n8n workflow definition
  - Telegram Trigger
  - Namespace Selector
  - IF Node for mode handling
  - Pinecone Vector Store integration
  - OpenAI Embeddings
  - AI Agent with RAG
  - Simple Memory management
  - Telegram Reply nodes

#### `pinecone/`
- **upload.py** - Document upload script
  - Reads documents from sample-data/
  - Generates embeddings with OpenAI
  - Uploads vectors to Pinecone with metadata
  - Batch processing support
  - Error handling and logging
  
- **schema.md** - Vector database schema documentation
  - Vector dimensions and metrics
  - Metadata schema definition
  - Index configuration
  - Document processing instructions

- **sample-data/** - Example documents for knowledge bases
  - **README.md** - Guide for sample data management
  - **studenthandbook_attendance.txt** - Student attendance policies
  - **studenthandbook_calendar.txt** - Academic calendar and dates
  - **recipes_paneer.txt** - Paneer butter masala recipe
  - **recipes_tikka.txt** - Chicken tikka masala recipe
  - **onboarding_day1.txt** - Employee first day guide
  - **onboarding_benefits.txt** - Employee benefits summary

#### `utils/`
- **splitter.py** - Advanced text processing utility
  - Multiple chunking strategies (sentences, paragraphs, characters)
  - Document preprocessing (HTML removal, URL cleaning)
  - Metadata extraction
  - Chunk validation
  - Batch document processing

### 📂 `docs/` - Documentation

#### `README-assets/` - Documentation images
- *Placeholder for workflow.png*
- *Placeholder for architecture.png*
- *Placeholder for banner.png*

#### Files
- **usage-examples.md** - Detailed usage examples and scenarios

---

## File Purposes Quick Reference

| File | Type | Purpose |
|------|------|---------|
| README.md | Doc | Main project documentation |
| SETUP.md | Doc | Step-by-step setup guide |
| QUICKSTART.md | Doc | 5-minute quick start |
| PROJECT_STATUS.md | Doc | Project completion status |
| config.json | Config | Project settings |
| .env.example | Config | API key template |
| requirements.txt | Config | Python dependencies |
| brainwave-bot.json | Code | n8n workflow |
| upload.py | Code | Document uploader |
| splitter.py | Code | Text processing |
| sample-data/*.txt | Data | Knowledge base documents |

---

## Knowledge Base Namespaces

### Student Handbook
**Files**:
- studenthandbook_attendance.txt
- studenthandbook_calendar.txt

**Sample Queries**:
- "What is the attendance requirement?"
- "When does spring semester start?"

### Recipes
**Files**:
- recipes_paneer.txt
- recipes_tikka.txt

**Sample Queries**:
- "Give me a paneer recipe"
- "How to make chicken tikka?"

### Onboarding
**Files**:
- onboarding_day1.txt
- onboarding_benefits.txt

**Sample Queries**:
- "What should I do on my first day?"
- "What are the employee benefits?"

---

## File Relationships

```
brainwave-bot.json (Workflow)
    ↓
Uses credentials from: .env (from .env.example)
    ↓
Calls APIs:
    - OpenAI (embeddings & GPT-4o)
    - Pinecone (vector search)
    - Telegram (messaging)
    ↓
Pulls documents from: upload.py
    ↓
Processes documents using: splitter.py
    ↓
Stores in Pinecone: sample-data/*.txt files
    ↓
Configured by: config.json
```

---

## Setup Checklist

- [ ] Fill in `.env` with API keys from `.env.example`
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Review `config.json` for customization needs
- [ ] Upload sample data: `python src/pinecone/upload.py`
- [ ] Import workflow into n8n: `src/workflow/brainwave-bot.json`
- [ ] Configure n8n credentials (Telegram, OpenAI, Pinecone)
- [ ] Activate workflow in n8n
- [ ] Test with sample queries in Telegram

---

## File Access Guide

### To Get Started
1. Read: `README.md` or `QUICKSTART.md`
2. Copy: `.env.example` → `.env`
3. Edit: `.env` with your API keys

### To Understand Architecture
1. Read: `README.md` (Architecture section)
2. Review: `config.json`
3. Check: `src/workflow/brainwave-bot.json`

### To Add Documents
1. Check: `src/pinecone/sample-data/README.md`
2. Add: New .txt files to sample-data/
3. Run: `python src/pinecone/upload.py`

### To Customize
1. Edit: `config.json`
2. Modify: n8n workflow nodes
3. Adjust: `splitter.py` chunking parameters

### To Troubleshoot
1. Check: `SETUP.md` (Troubleshooting section)
2. Review: `QUICKSTART.md` (Common issues)
3. Look: n8n logs for error details

---

**Total Files**: 20+
**Total Size**: ~100KB
**Ready to Deploy**: ✅ Yes

Last Updated: November 16, 2025
