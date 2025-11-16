# 🚀 Quick Start Guide - BrainWave Bot

Get up and running in 5 minutes!

## Prerequisites Checklist
- [ ] Python 3.8+ installed
- [ ] n8n running locally or in cloud
- [ ] OpenAI API key
- [ ] Pinecone API key
- [ ] Telegram Bot token

## Step 1: Setup (2 minutes)

```bash
# Clone/navigate to project
cd BrainWave-Bot

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
copy .env.example .env
# Edit .env with your API keys
```

## Step 2: Prepare Documents (1 minute)

Sample documents are already in `src/pinecone/sample-data/`

No action needed - they're ready to upload!

## Step 3: Upload to Pinecone (1 minute)

```bash
cd src/pinecone
python upload.py
# Confirm upload when prompted
```

## Step 4: Configure n8n (1 minute)

1. Open n8n: http://localhost:5678
2. Go to **Workflows → Import from File**
3. Select `src/workflow/brainwave-bot.json`
4. Update credentials:
   - Telegram Bot Token
   - OpenAI API Key
   - Pinecone API Key
5. Click **Activate** to start the workflow

## Step 5: Test! (Done)

Open Telegram and:

```
/studenthandbook
→ Bot: "set to studenthandbook"

What is the attendance policy?
→ Bot: [RAG response from knowledge base]
```

## Common Commands

```
/studenthandbook   # Switch to student handbook
/recipes          # Switch to recipes
/onboarding       # Switch to onboarding

"Your question here"  # Bot queries current namespace
```

## What Each File Does

| File | Purpose |
|------|---------|
| `src/workflow/brainwave-bot.json` | n8n workflow (main bot logic) |
| `src/pinecone/upload.py` | Uploads documents to vector DB |
| `src/utils/splitter.py` | Splits documents into chunks |
| `.env.example` | Template for API keys |
| `config.json` | Project configuration |
| `SETUP.md` | Detailed setup guide |

## Troubleshooting

### Bot not responding?
```bash
# Check n8n workflow is Active
# Verify Telegram token in credentials
# Check n8n logs for errors
```

### Documents not found?
```bash
# Re-run upload
cd src/pinecone
python upload.py

# Verify Pinecone namespaces:
# studenthandbook, recipes, onboarding
```

### API Key errors?
```bash
# Check .env file has your real keys
# No trailing spaces!
# Verify keys are still valid in respective dashboards
```

## Next Steps

1. **Add Your Own Documents**
   - Place .txt files in `src/pinecone/sample-data/namespace/`
   - Run `python upload.py` again

2. **Customize Bot Behavior**
   - Edit AI Agent prompt in n8n workflow
   - Adjust temperature, top_k in config.json

3. **Deploy to Production**
   - Use n8n cloud or self-hosted
   - Configure webhook URL in Telegram
   - Monitor bot performance

## Full Documentation

For detailed setup: See `SETUP.md`
For workflow details: See `README.md`
For sample data: See `src/pinecone/sample-data/README.md`

---

**Need Help?**
- Check troubleshooting in SETUP.md
- Review n8n logs: Settings → Logs
- Verify Pinecone console for vectors

**Happy Bot Building! 🎉**
