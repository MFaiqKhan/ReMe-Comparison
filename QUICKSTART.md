# Quick Start Guide

## TL;DR

```bash
cd reme-demo
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your OPENROUTER_API_KEY
python run_comparison.py
```

## What This Demo Does

Proves that AI agents with memory are **dramatically better** than those without.

**The Experiment:**
- Same conversation
- Same LLM (Claude 3.5 Sonnet via OpenRouter)
- Only difference: One has ReMe memory, one doesn't

**The Result:**
- Agent WITHOUT memory: Forgets user preferences, asks same questions repeatedly
- Agent WITH memory: Remembers everything, provides personalized responses

## Getting Your OpenRouter API Key

1. Go to <https://openrouter.ai/keys>
2. Sign up (free tier available)
3. Create a new API key
4. Copy it to your `.env` file:

```env
OPENROUTER_API_KEY=sk-or-v1-...
```

## Running the Demo

```bash
python run_comparison.py
```

You'll see:
- ✅ Real-time colored terminal output
- ✅ Side-by-side comparison of both agents
- ✅ Generated report in `results/comparison_report.md`
- ✅ Memory files in `memories/` (ReMe agent only)

## What Gets Created

```
results/
└── comparison_report.md    # Detailed comparison of both agents

memories/
├── MEMORY.md              # Human-readable memory (fallback mode)
├── memory_data.json       # Structured memory (fallback mode)
└── reme_db/               # ReMe database (if ReMe installed)
```

## Expected Output

### Session 1: User introduces themselves
Both agents respond politely.

### Session 2: New session starts (context reset)
**User:** "Can you show me a code example?"

❌ **Agent WITHOUT Memory:**
```
"Sure! What programming language would you like?"
```
(Forgot the user prefers Python)

✅ **Agent WITH Memory:**
```
"Here's a Python example since you prefer it..."
```
(Remembered from Session 1!)

### Session 3: Direct memory test
**User:** "What industry did I say I work in?"

❌ **Agent WITHOUT Memory:**
```
"I don't have that information from our conversation."
```

✅ **Agent WITH Memory:**
```
"You work in fintech, specifically building trading systems."
```

## Testing Individual Agents

```bash
# Test baseline agent
python agent_without_reme.py

# Test ReMe agent
python agent_with_reme.py
```

## Troubleshooting

### "No module named 'reme'"
The demo includes a fallback memory system. If you want the full ReMe:
```bash
pip install reme-ai
```

### "OPENROUTER_API_KEY not found"
```bash
cp .env.example .env
# Edit .env and add your key
```

### "Rate limit exceeded"
Wait 10 seconds and try again, or upgrade your OpenRouter plan.

## Next Steps

1. ✅ Run the demo
2. ✅ Check `results/comparison_report.md`
3. ✅ Inspect `memories/MEMORY.md`
4. 🎯 Modify `demo_scenario.py` with your own test cases
5. 🎯 Share your results on LinkedIn!

## Why This Matters

Most AI agents today have **zero memory** between sessions. They:
- Ask the same questions repeatedly
- Can't personalize responses
- Waste user time
- Feel like toys, not tools

**Adding memory changes everything.**

This demo proves it with code, not marketing.

## For Your LinkedIn Post

After running the demo, screenshot:
1. The terminal output (Session 2 comparison)
2. The comparison table from `results/comparison_report.md`
3. The `memories/MEMORY.md` file showing what was remembered

Post template in [LINKEDIN_POST.md](LINKEDIN_POST.md)
