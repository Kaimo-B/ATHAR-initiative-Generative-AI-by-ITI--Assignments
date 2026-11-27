# Assignment 3: Complete Package

## 📋 Package Contents

### Core Assignment Files (`assignment_3/assignment_3/`)
1. **assignment_3.py** (14.4 KB)
   - Main Python script with Chat Completion API integration
   - Implements token counting and cost analysis
   - Includes 4 example use cases with different prompt templates
   - Full error handling and metrics tracking

2. **requirements.txt** (35 B)
   - Python dependencies: python-dotenv, requests, tiktoken
   - Minimal dependencies for easy setup

3. **.env.example** (241 B)
   - Template for environment variables
   - Instructions for getting OpenAI API key

4. **README.md** (5 KB)
   - Comprehensive documentation
   - Setup instructions
   - Feature explanations
   - Troubleshooting guide

### Supporting Documentation

5. **QUICK_START.md** (5.4 KB)
   - 5-minute setup guide
   - Common issues and solutions
   - Key concepts explained simply
   - Modification examples

6. **IMPLEMENTATION_SUMMARY.md** (9 KB)
   - Detailed implementation overview
   - Class and method explanations
   - Cost estimation reference
   - Comparison with Assignment 1

7. **COURSE_MODULE.md** (10.9 KB)
   - Week 03 learning objectives
   - In-depth topic explanations
   - Real-world applications
   - Extension challenges
   - Assessment rubric

8. **THIS FILE** - Complete package overview

---

## 🎯 Quick Navigation

### For Getting Started
→ Start with **QUICK_START.md** (5 minutes)

### For Running the Code
→ Follow **README.md** in `assignment_3/assignment_3/` folder

### For Understanding the Code
→ Read **IMPLEMENTATION_SUMMARY.md** (then examine `assignment_3.py`)

### For Learning Context
→ Study **COURSE_MODULE.md** for Week 03 theory

---

## 📂 Directory Structure

```
assignment_3/
├── assignment_3/                    ← Main assignment folder
│   ├── assignment_3.py             ← Main script (1,400+ lines)
│   ├── README.md                   ← Setup & usage guide
│   ├── requirements.txt            ← Dependencies
│   ├── .env.example                ← Config template
│   └── .env                        ← (Create this) Your API key
│
├── QUICK_START.md                  ← Start here!
├── IMPLEMENTATION_SUMMARY.md       ← Code explanation
├── COURSE_MODULE.md                ← Learning material
└── ASSIGNMENT_3_PACKAGE/           ← This file
```

---

## ✅ What's Included

### Code Features
✓ Direct OpenAI Chat Completion API integration
✓ Automated token counting using tiktoken
✓ Real-time cost calculation
✓ 4 prompt templates (Code Review, Summarization, Q&A, Creative Writing)
✓ Comprehensive error handling
✓ Dataclass-based metrics tracking
✓ Type hints throughout
✓ Clean, documented code

### Documentation Features
✓ Setup instructions for Windows/PowerShell
✓ API key management guide
✓ Cost estimation reference
✓ Troubleshooting guide
✓ Extension ideas
✓ Security best practices
✓ Real-world application examples
✓ Assessment criteria

---

## 🚀 Getting Started (3 Steps)

### Step 1: Get API Key
Visit https://platform.openai.com/api-keys and create a key

### Step 2: Setup Environment
```powershell
cd D:\Data\Athar_Course
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\assignment_3\requirements.txt
Copy-Item .\assignment_3\.env.example .\assignment_3\.env
```

### Step 3: Add Key and Run
```powershell
# Edit .\assignment_3\.env and replace your-api-key-here
.\.venv\Scripts\python.exe .\assignment_3\assignment_3.py
```

---

## 📊 Expected Output

The script will:
1. Execute 4 different API calls
2. Display each response
3. Show token usage (prompt, completion, cumulative)
4. Calculate costs (input, output, total, running total)
5. Provide session summary

**Expected total cost per run: ~$0.01** (less than 2 cents!)

---

## 💡 Key Learning Points

### Concept | What You'll Learn
-----------|------------------
**Tokens** | How AI APIs measure and price usage
**Pricing** | Different models cost different amounts
**APIs** | How to authenticate and call production services
**Cost Optimization** | Choosing models based on cost/quality tradeoff
**Prompt Engineering** | Structuring prompts for consistent results
**Error Handling** | Managing real-world API failures

---

## 🔄 Assignment Flow

```
Start → Setup .env → Run Script → View Output
  ↓                                    ↓
Read Quick Start         Token Usage + Cost Analysis
  ↓                                    ↓
Read Implementation                 Success!
Summary and Study Code
```

---

## 🎓 Learning Objectives Met

After completing this assignment, you will understand:

1. **Direct API Integration**
   - REST API requests with authentication
   - Bearer token authentication
   - Request/response handling

2. **Token Economics**
   - Token-based pricing models
   - Cost calculation formulas
   - Model comparison and selection

3. **Prompt Engineering**
   - System instructions for AI behavior
   - Prompt templates for consistency
   - Different templates for different tasks

4. **Cost Analysis**
   - Real-time cost tracking
   - Per-call and cumulative metrics
   - Cost optimization strategies

5. **Production Considerations**
   - Error handling patterns
   - API key management
   - Security best practices

---

## 📈 Cost Reference

Using gpt-4o-mini (cheapest model):

| Task | Approx Tokens | Approx Cost |
|------|---------------|------------|
| Code Review | 429 | $0.002 |
| Summarize Article | 350 | $0.0015 |
| Q&A Pair | 290 | $0.0012 |
| Creative Writing | 410 | $0.0018 |
| **Total Run** | **1,479** | **$0.0065** |

---

## 🛠️ Customization Options

### Change Model
Edit `assignment_3\.env`:
```
OPENAI_MODEL=gpt-4o  # Try: gpt-4o, gpt-4-turbo, gpt-3.5-turbo
```

### Add Custom Template
1. Add to `PROMPT_TEMPLATES` dict in `assignment_3.py`
2. Add to `PromptTemplate` enum
3. Use with `call_with_template()`

### Adjust Temperature
Edit `assignment_3.py`:
```python
client = ChatCompletionClient(api_key, temperature=0.7)
# 0.0 = deterministic, 2.0 = creative
```

---

## 🔐 Security Checklist

- [ ] API key added to `.env` (not in code)
- [ ] `.env` file never committed to Git
- [ ] `.gitignore` includes `.env` and `.venv`
- [ ] No API keys printed to console
- [ ] Keys rotated periodically
- [ ] Cost monitoring enabled

---

## 📞 Support & Troubleshooting

### Quick Fixes
| Problem | Solution |
|---------|----------|
| "Invalid API key" | Check key at https://platform.openai.com/api-keys |
| "Model not found" | Verify model name in `.env` |
| "ModuleNotFoundError" | Run: `pip install -r requirements.txt` |
| "Connection timeout" | Check internet and OpenAI status |

### Detailed Help
See **README.md** → Troubleshooting section

---

## 🎯 Success Criteria

Your assignment is successful when:

✓ Script runs without errors
✓ All 4 examples execute
✓ Token counts are displayed
✓ Costs are calculated and shown
✓ Output matches expected format
✓ No API key in code or git history

---

## 🚀 Next Steps After Completion

1. **Experiment**: Try different models and compare costs
2. **Extend**: Add custom prompt templates
3. **Optimize**: Implement caching to reduce costs
4. **Scale**: Process batch requests
5. **Monitor**: Track usage over time
6. **Share**: Compare cost savings across models

---

## 📚 Additional Resources

- **OpenAI API Docs**: https://platform.openai.com/docs
- **Model Pricing**: https://openai.com/pricing/
- **Token Tokenizer**: https://platform.openai.com/tokenizer
- **Best Practices**: https://platform.openai.com/docs/guides/production-best-practices

---

## 📋 File Sizes at a Glance

| File | Size | Purpose |
|------|------|---------|
| assignment_3.py | 14 KB | Main script |
| README.md | 5 KB | Complete documentation |
| QUICK_START.md | 5 KB | 5-minute setup |
| IMPLEMENTATION_SUMMARY.md | 9 KB | Code explanation |
| COURSE_MODULE.md | 11 KB | Learning material |
| requirements.txt | <1 KB | Dependencies |
| .env.example | <1 KB | Config template |

**Total Documentation**: ~35 KB (highly detailed!)

---

## 🎓 Comparison with Assignment 1

| Aspect | Assignment 1 | Assignment 3 |
|--------|------------|------------|
| **API Type** | Public data retrieval | Generative AI |
| **Data Model** | Structured JSON | Natural language |
| **Complexity** | 60 lines | 400+ lines |
| **Topics** | Basic API usage | Tokens, Pricing, Prompts |
| **Cost Model** | Free tier with limits | Pay-per-token |
| **Real-world Use** | Data fetching | AI reasoning |

---

## ✨ Why This Assignment Matters

This assignment bridges the gap between **theoretical knowledge** of APIs and **practical experience** with production AI services. You'll learn:

- How to work with industry-standard tools
- Real cost implications of AI API usage
- Professional error handling patterns
- Security and secret management best practices
- Optimization strategies for cost and performance

**This is the kind of work AI engineers do daily!**

---

## 🎯 Final Checklist

Before submitting, verify:
- [ ] Code runs without errors
- [ ] All 4 examples execute successfully
- [ ] Token usage is displayed correctly
- [ ] Cost calculation is shown
- [ ] API key is NOT in any committed files
- [ ] `.env` is added to `.gitignore`
- [ ] Code includes comments where needed
- [ ] README instructions are followed

---

## 📞 Getting Help

1. **Code not working?** → Check **README.md** Troubleshooting
2. **Don't understand concepts?** → Read **COURSE_MODULE.md**
3. **Can't get started?** → Follow **QUICK_START.md**
4. **Want to modify?** → See **IMPLEMENTATION_SUMMARY.md** code sections

---

**Happy learning! This assignment represents real, production-grade AI development.** 🚀

Remember: The goal is not just to run the code, but to understand how modern AI tools work and how to use them responsibly and cost-effectively.
