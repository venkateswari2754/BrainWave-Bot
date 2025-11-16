# BrainWave-Bot Usage Examples

## Overview
This document provides usage examples for the BrainWave-Bot healthcare AI assistant.

## Example 1: Basic Query
```
User: "What are the symptoms of diabetes?"
Bot: [Retrieves relevant documents from Pinecone and provides detailed response]
```

## Example 2: Document Search
```
User: "Find guidelines for hypertension management"
Bot: [Searches vector database and returns relevant healthcare guidelines]
```

## Example 3: Medical Recommendations
```
User: "What treatment options are available for COVID-19?"
Bot: [Provides evidence-based recommendations from healthcare database]
```

## Integration Points
- n8n Workflow: Orchestrates the bot operations
- Pinecone: Vector database for semantic search
- OpenAI: LLM for natural language understanding

## Setup Instructions
1. Configure environment variables
2. Upload healthcare documents to Pinecone
3. Set up n8n workflow
4. Deploy and test the bot
