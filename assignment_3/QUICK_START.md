# Assignment 3 - Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Get Your OpenAI API Key (2 minutes)
1. Go to https://platform.openai.com/api-keys
2. Sign up or log in with your OpenAI account
3. Click "Create new secret key"
4. Copy the key (you won't see it again!)

### Step 2: Create the .env File (1 minute)
```powershell
# From repository root
cd D:\Data\Athar_Course
Copy-Item .\assignment_3\.env.example .\assignment_3\.env
```

### Step 3: Add Your API Key (1 minute)
Open `assignment_3\.env` and replace:
```
OPENAI_API_KEY=your-api-key-here
```
with your actual key.

### Step 4: Run It (1 minute)
```powershell
# First time setup
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\assignment_3\requirements.txt

# Run the script
.\.venv\Scripts\python.exe .\assignment_3\assignment_3.py
```

## ✅ Success Indicators

You should see:
- ✓ Four API calls executing (Code Review, Summarization, Q&A, Creative Writing)
- ✓ Token usage displayed (prompt, completion, cumulative)
- ✓ Cost analysis showing input, output, and total costs
- ✓ No errors about missing API key or authentication

## 💡 Key Concepts

| Concept | What It Means | Example |
|---------|--------------|---------|
| **Tokens** | Units that APIs charge for | "Hello world" ≈ 2 tokens |
| **Prompt Tokens** | Tokens in your input message | Your question |
| **Completion Tokens** | Tokens in AI's response | AI's answer |
| **Model Pricing** | Cost per 1000 tokens | gpt-4o-mini: $0.0015 per 1K input tokens |
| **System Message** | Instructions for AI behavior | "You are an expert code reviewer" |

## 📊 Understanding the Output

```
Token Usage:
  Prompt tokens:      142         ← Words you send (≈55 words)
  Completion tokens:  287         ← Words AI returns (≈215 words)
  Total tokens:       429         ← Total for this call
  Cumulative tokens:  429         ← Running total

Cost Analysis:
  Input cost:    $0.000213       ← 142 × ($0.0015/1000)
  Output cost:   $0.001722       ← 287 × ($0.006/1000)
  Total cost:    $0.001935       ← Combined
  Running total: $0.001935       ← All calls so far
```

## 🎯 What Gets Tested

The script demonstrates:
1. ✓ Correct API endpoint usage
2. ✓ Proper authentication handling
3. ✓ Accurate token counting
4. ✓ Correct cost calculation
5. ✓ Error handling for common issues
6. ✓ Multiple prompt template patterns
7. ✓ Clean code organization with classes

## ⚠️ Common Issues

**Q: "Invalid API key provided"**
- A: Check https://platform.openai.com/api-keys for the right key
- Ensure no extra spaces in .env file

**Q: "Model not found"**
- A: Check OPENAI_MODEL in .env matches a valid model name
- Try: `gpt-4o-mini` (default), `gpt-4o`, `gpt-3.5-turbo`

**Q: "ModuleNotFoundError: No module named 'openai'"**
- A: Run: `.\.venv\Scripts\python.exe -m pip install -r .\assignment_3\requirements.txt`

**Q: Script works but no cost shown**
- A: Check that your model is in MODEL_PRICING dict
- Try a different model like `gpt-4o-mini`

## 🔍 Modifying the Script

### Change the Model
Edit `assignment_3\.env`:
```
OPENAI_MODEL=gpt-4o  # Try different models
```

### Adjust Temperature (Creativity)
Edit `assignment_3.py`, find this line and change the value:
```python
response = client.call_chat_completion(messages, temperature=0.7)
        # 0.0 = deterministic, 2.0 = very random
```

### Add Custom Prompts
Add a new template to `PROMPT_TEMPLATES`:
```python
PROMPT_TEMPLATES = {
    "my_template": {
        "system": "You are a helpful assistant that...",
        "user_template": "Do something with: {input}",
    },
    # ... existing templates
}
```

Then create an enum:
```python
class PromptTemplate(str, Enum):
    MY_TEMPLATE = "my_template"
    # ... existing
```

And use it:
```python
response = client.call_with_template(
    PromptTemplate.MY_TEMPLATE,
    input="your content here",
)
```

## 📈 Expected Costs

Typical usage:
- One script run: **~$0.002** (less than a penny!)
- 100 calls: **~$0.20**
- 1,000 calls: **~$2.00**

Costs with gpt-4o-mini (cheapest model):
- 1,000 input tokens: **$0.0015**
- 1,000 output tokens: **$0.0060**

## 🎓 Learning Path

1. **Run the script** to see it work
2. **Read the README.md** for detailed documentation
3. **Examine the code** in assignment_3.py
4. **Modify examples** to test different prompts
5. **Add error handling** for edge cases
6. **Extend with features** like streaming or batch processing

## 📚 Additional Resources

- **OpenAI Docs**: https://platform.openai.com/docs
- **Model Pricing**: https://openai.com/pricing/
- **Token Calculator**: Try the web version at https://platform.openai.com/tokenizer
- **Best Practices**: https://platform.openai.com/docs/guides/production-best-practices

## ✨ Next Steps

After getting this working:
1. Try using a different OpenAI model
2. Create a custom prompt template
3. Modify the temperature value and see how responses change
4. Calculate which model is most cost-effective for your use case
5. Add a feature like response caching to reduce costs

---

**Need help?** Check the README.md for comprehensive documentation!
