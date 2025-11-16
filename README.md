# 📘 BrainWave Bot

**AI-powered Telegram Knowledge Assistant** (n8n + OpenAI + Pinecone RAG)

BrainWave Bot is an intelligent Telegram chatbot built using n8n, OpenAI GPT-4o, and Pinecone vector search. It allows users to query multiple custom knowledge bases—such as Student Handbook, Recipes, or Onboarding Guides—directly from Telegram using natural language.

The bot uses a powerful RAG pipeline, namespace switching, and per-user memory to ensure highly accurate, contextual, and hallucination-free responses.

## 🚀 Features

### 🔹 Multi-Knowledge Base Support
Users can switch between databases using simple commands:
- `/studenthandbook`
- `/recipes`
- `/onboarding`

### 🔹 Intelligent Namespace Memory
The bot remembers each user's last selected knowledge base globally.

### 🔹 RAG (Retrieval-Augmented Generation)
- Embeddings generated via OpenAI
- Semantic search performed through Pinecone
- Responses generated with GPT-4o, strictly bound to retrieved context
- Safe fallback when info is not found: *"Sorry!! I cannot find the relevant information in the knowledge base."*

### � Zero Hallucination Design
The AI Agent receives strict instructions to prevent out-of-scope answers.

### 🔹 Conversation Memory
Short-term message context stored using Memory Buffer Window.

### 🔹 Clean, Modular n8n Workflow
Built with reusable nodes:
- Telegram Trigger
- Namespace Selector (custom function)
- Pinecone Vector Store
- OpenAI Chat Model
- AI Agent
- Simple Memory
- IF Node (mode handling)
- Telegram Replies

## Project Structure
```
brainwave-bot/
│
├── src/
│   ├── workflow/
│   │   └── brainwave-bot.json          # n8n workflow file
│   │
│   ├── pinecone/
│   │   ├── upload.py                   # script to upload documents to Pinecone
│   │   ├── schema.md                   # instructions for vector setup
│   │   └── sample-data/                # example docs
│   │
│   └── utils/
│       └── splitter.py                 # document chunking / preprocessing helpers
│
├── docs/
│   ├── README-assets/
│   │   ├── workflow.png                # workflow screenshot
│   │   ├── architecture.png            # architecture diagram
│   │   └── banner.png                  # project banner
│   │
│   └── usage-examples.md               # detailed usage guide
│
├── .gitignore
├── README.md                           # this file
├── LICENSE
└── requirements.txt                    # Python dependencies
```

## 🧠 Architecture Overview

```
User (Telegram)
       │
       ▼
Telegram Trigger ─────► Namespace Selector
                              │
                  ┌───────────┴───────────┐
                  ▼                       ▼
              Mode = set            Mode = query
                  │                       │
                  ▼                       ▼
        Telegram Reply1           RAG Pipeline (AI Agent)
                                         │
                      ┌──────────────────┼─────────────────┐
                      ▼                  ▼                 ▼
              Pinecone Vector     Simple Memory      OpenAI GPT-4o
                      │                  │                 │
                      └─────────────► AI Agent ◄───────────┘
                                         │
                                         ▼
                                 Telegram Reply
```

## 📁 Tech Stack

| Component | Technology |
|-----------|-----------|
| Workflow Engine | n8n |
| LLM | OpenAI GPT-4o |
| Embeddings | OpenAI Embeddings (512D) |
| Vector DB | Pinecone |
| Messaging Platform | Telegram Bot API |
| Framework | LangChain (via n8n) |

## 🔧 Setup Instructions

### 1. Prerequisites
- n8n (self-hosted or cloud)
- Telegram Bot Token (via BotFather)
- Pinecone API Key & Index
- OpenAI API Key

### 2. Import the Workflow
1. Download the JSON: `brainwave-bot.json`
2. In n8n → Workflows → Import from File
3. Select the JSON file

### 3. Configure Credentials
Inside n8n, set up the following credentials:
- Telegram API
- OpenAI API
- Pinecone API

Ensure they match the names used inside the workflow.

### 4. Prepare Pinecone Database
Create three namespaces:
- `studenthandbook`
- `recipes`
- `onboarding`

Each namespace should be filled with vectorized document chunks.

### 5. Start the Bot
Once activated:
- Send any message in Telegram
- Or run commands like `/recipes`, `/studenthandbook`, etc.

BrainWave Bot will respond intelligently based on selected namespace.

## 🧪 Usage Examples

### Example 1
**User:**
```
/studenthandbook
```
**Bot:**
```
set to studenthandbook
```

### Example 2
**User:**
```
"What is the attendance requirement?"
```
**Bot (RAG):**
```
Returns precise info only if found in studenthandbook namespace.
```

### Example 3
**User:**
```
"Give me a paneer recipe."
```
**Bot:**
```
Responds from the recipes namespace only.
```

## 📸 Screenshots
(You can update this later after taking workflow screenshots.)

![BrainWave Bot Workflow](docs/README-assets/workflow.png)
![Architecture Diagram](docs/README-assets/architecture.png)

## 🌟 Why BrainWave Bot?

✅ Clean, scalable architecture

✅ Perfect for Telegram knowledge assistants

✅ Fast setup using n8n

✅ Human-like accuracy without hallucinations

✅ Easily extended to ANY custom database or domain

## License
This project is licensed under the MIT License - see the `LICENSE` file for details.

## Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

## Support
For issues and questions, please create an issue in the repository.

---
**BrainWave Bot** - Intelligent Telegram Knowledge Assistant with RAG & Zero Hallucinations
