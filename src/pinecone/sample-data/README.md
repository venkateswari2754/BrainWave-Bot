# Sample Data Documentation

This folder contains example documents organized by namespace for the BrainWave Bot. Each namespace represents a different knowledge base that the bot can query.

## Folder Structure

```
sample-data/
├── studenthandbook_attendance.txt    # Student attendance policies
├── studenthandbook_calendar.txt      # Academic calendar
├── recipes_paneer.txt                # Paneer butter masala recipe
├── recipes_tikka.txt                 # Chicken tikka masala recipe
├── onboarding_day1.txt              # Employee first day guide
└── onboarding_benefits.txt          # Employee benefits summary
```

## Namespaces

### 1. Student Handbook
**Files**: studenthandbook_*.txt

Contains academic policies, schedules, and student guidelines.

**Sample Queries**:
- "What is the attendance requirement?"
- "When does the spring semester start?"
- "What are the course add/drop deadlines?"

**Files**:
- `studenthandbook_attendance.txt` - Attendance policies and academic impact
- `studenthandbook_calendar.txt` - Academic calendar with key dates

### 2. Recipes
**Files**: recipes_*.txt

Contains cooking recipes and food preparation guides.

**Sample Queries**:
- "Give me a paneer recipe"
- "How to make chicken tikka masala?"
- "What ingredients do I need for paneer butter masala?"

**Files**:
- `recipes_paneer.txt` - Paneer butter masala with detailed instructions
- `recipes_tikka.txt` - Chicken tikka masala with marination tips

### 3. Onboarding
**Files**: onboarding_*.txt

Contains employee onboarding information and HR policies.

**Sample Queries**:
- "What should I do on my first day?"
- "What are the employee benefits?"
- "What is the lunch break time?"

**Files**:
- `onboarding_day1.txt` - First day orientation and schedules
- `onboarding_benefits.txt` - Comprehensive benefits summary

## How to Add New Documents

### Step 1: Create Text File
Create a new `.txt` file with meaningful content:
```
namespace_documentname.txt
```

### Step 2: Place in Correct Namespace
Organize files by namespace:
```
sample-data/
├── studenthandbook_*
├── recipes_*
└── onboarding_*
```

### Step 3: Upload to Pinecone
```bash
cd src/pinecone
python upload.py
```

## Document Format Guidelines

### Optimal Structure
- **Length**: 500-2000 characters per document
- **Structure**: Clear sections with headings
- **Language**: Simple, direct language
- **Information**: Factual and up-to-date

### Best Practices
1. ✅ Use clear headings and bullet points
2. ✅ Include actionable information
3. ✅ Keep paragraphs short (3-4 sentences)
4. ✅ Avoid jargon when possible
5. ✅ Include examples where relevant
6. ✅ Proofread for accuracy

### What to Avoid
1. ❌ Very long paragraphs (>5 sentences)
2. ❌ Complex technical jargon without explanation
3. ❌ Irrelevant or outdated information
4. ❌ Excessive formatting or special characters
5. ❌ Duplicate information

## Testing Documents

### Upload Test
```bash
python upload.py
```
Follow prompts and confirm upload.

### Query Test in Telegram
```
/studenthandbook
What is the attendance requirement?

/recipes
Give me a paneer recipe

/onboarding
What are the benefits?
```

## Document Versioning

When updating existing documents:
1. Keep backup of original file
2. Update the .txt file with new content
3. Re-run `upload.py` to sync with Pinecone
4. Test queries to verify changes

## Example Query Flow

**User sends**: `/studenthandbook`
- Bot sets namespace to `studenthandbook`
- Bot confirms: "Set to studenthandbook"

**User sends**: "What is the attendance policy?"
- Bot searches `studenthandbook` namespace
- Uses `studenthandbook_attendance.txt` content
- Returns relevant information from the document

## Support for Additional Knowledge Bases

To add new knowledge bases:

1. Create new namespace in Pinecone console
2. Create folder in `sample-data/` with namespace name
3. Add documents following the naming convention: `namespace_documentname.txt`
4. Run `python upload.py` to populate the namespace
5. Add command to n8n workflow Namespace Selector

## Performance Tips

- **Document Size**: Optimal size is 1000-1500 characters
- **Chunk Size**: Default is 1000 characters with 100 character overlap
- **Search Speed**: Usually returns results within 1-2 seconds
- **Memory**: Each document is cached for faster retrieval

## Troubleshooting

### Issue: Document not appearing in search results
- ✅ Verify file is in correct namespace folder
- ✅ Run `upload.py` again to re-sync
- ✅ Check Pinecone index in console

### Issue: Query returns irrelevant results
- ✅ Add more specific documents
- ✅ Include sample queries in document
- ✅ Review and update document content

### Issue: Upload fails
- ✅ Verify Pinecone API key is correct
- ✅ Check internet connection
- ✅ Review error message in terminal

---

**Happy documenting! 📚**
