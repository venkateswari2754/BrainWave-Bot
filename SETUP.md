# 🚀 BrainWave Bot - Complete Setup Guide

## Prerequisites Installation

### 1. Install Python (3.8+)
```bash
# Verify Python installation
python --version
```

### 2. Clone or Download Project
```bash
cd path/to/BrainWave-Bot
```

### 3. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

## API Keys & Credentials Setup

### 1. OpenAI API Key
- Visit: https://platform.openai.com/api-keys
- Create a new secret key
- Copy the key to `.env` file as `OPENAI_API_KEY`

### 2. Pinecone Setup
- Sign up: https://www.pinecone.io
- Create a new project
- Create an index with dimension `512` (for text-embedding-3-small)
- Copy API key to `.env` as `PINECONE_API_KEY`
- Create three namespaces:
  - `studenthandbook`
  - `recipes`
  - `onboarding`

### 3. Telegram Bot Setup
- Open Telegram and search for `@BotFather`
- Use command `/newbot` to create a new bot
- Copy the bot token to `.env` as `TELEGRAM_BOT_TOKEN`

### 4. Configure Environment Variables
```bash
# Copy the example file
cp .env.example .env

# Edit .env with your credentials
# Required:
#   - OPENAI_API_KEY
#   - PINECONE_API_KEY
#   - TELEGRAM_BOT_TOKEN
#   - PINECONE_INDEX_NAME
```

## n8n Workflow Setup

### 1. Install n8n
```bash
# Option 1: Using npm
npm install -g n8n

# Option 2: Using Docker
docker run -it --rm \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n
```

### 2. Start n8n
```bash
n8n start
# Access at: http://localhost:5678
```

### 3. Import Workflow
1. Open n8n in browser (http://localhost:5678)
2. Go to Workflows → Import from File
3. Select `src/workflow/brainwave-bot.json`
4. Click Import

### 4. Configure n8n Credentials
1. Go to Settings → Credentials
2. Add new credentials for:
   - **Telegram API**: Use your `TELEGRAM_BOT_TOKEN`
   - **OpenAI**: Use your `OPENAI_API_KEY`
   - **Pinecone**: Use your `PINECONE_API_KEY`

## Document Upload

### 1. Prepare Sample Documents
Create folder structure: `src/pinecone/sample-data/`
```
sample-data/
├── studenthandbook/
│   ├── attendance.txt
│   └── calendar.txt
├── recipes/
│   ├── paneer.txt
│   └── tikka.txt
└── onboarding/
    ├── welcome.txt
    └── benefits.txt
```

### 2. Upload Documents to Pinecone
```bash
cd src/pinecone
python upload.py
# Follow the prompts to confirm upload
```

### 3. Verify Upload
```bash
# Check Pinecone namespaces in UI
# Or use Pinecone CLI
pinecone list-indexes
```

## Testing the Bot

### 1. Start n8n Workflow
- In n8n UI, click "Activate" on the workflow
- Watch for webhook ready confirmation

### 2. Test in Telegram
1. Open Telegram
2. Find your bot (search by name you gave BotFather)
3. Send commands:
   ```
   /studenthandbook
   /recipes
   /onboarding
   ```
4. Send queries:
   ```
   "What is the attendance policy?"
   "Give me a paneer recipe"
   ```

## Troubleshooting

### Issue: "Invalid API Key"
- ✅ Verify API key is correctly copied to `.env`
- ✅ Check for trailing spaces in `.env`
- ✅ Ensure credentials are updated in n8n

### Issue: "Namespace not found"
- ✅ Create namespaces in Pinecone console
- ✅ Use correct namespace names in n8n workflow
- ✅ Run `upload.py` to populate vectors

### Issue: "Bot not responding"
- ✅ Verify workflow is "Active" in n8n
- ✅ Check n8n logs for errors
- ✅ Confirm Telegram token is correct
- ✅ Test webhook connectivity

### Issue: "Embedding generation failed"
- ✅ Check OpenAI API key is valid
- ✅ Verify account has sufficient quota
- ✅ Check API rate limits

## Project Structure Reference

```
BrainWave-Bot/
├── src/
│   ├── workflow/
│   │   └── brainwave-bot.json          # Main n8n workflow
│   ├── pinecone/
│   │   ├── upload.py                   # Document uploader
│   │   ├── schema.md                   # Vector database schema
│   │   └── sample-data/                # Document storage
│   └── utils/
│       └── splitter.py                 # Text chunking utilities
├── docs/
│   ├── README-assets/                  # Images & diagrams
│   └── usage-examples.md               # Usage guide
├── assets/
│   └── icons/                          # Bot branding
├── .env.example                        # Environment template
├── README.md                           # Main documentation
├── requirements.txt                    # Python dependencies
├── LICENSE                             # MIT License
└── SETUP.md                            # This file
```

## Next Steps

1. ✅ Update document samples in `sample-data/` with your data
2. ✅ Customize the AI Agent prompt in n8n workflow
3. ✅ Add additional namespaces as needed
4. ✅ Configure monitoring and logging
5. ✅ Deploy to production (e.g., AWS, Heroku)

## Support & Resources

- **n8n Documentation**: https://docs.n8n.io
- **Pinecone Documentation**: https://docs.pinecone.io
- **OpenAI API Reference**: https://platform.openai.com/docs
- **Telegram Bot API**: https://core.telegram.org/bots/api

---

**Happy bot building! 🚀**
