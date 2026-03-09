# Installing ReMeLight

ReMeLight is the file-based memory system from the ReMe project. It's simpler than the vector-based system and perfect for this demo.

## Installation Options

### Option 1: Install from Source (Recommended)

```bash
# Clone the ReMe repository
git clone https://github.com/agentscope-ai/ReMe.git
cd ReMe

# Install ReMeLight (light version, no vector dependencies)
pip install -e ".[light]"
```

### Option 2: Use Simple Memory Fallback (No Installation)

The demo includes a built-in fallback memory system. If ReMeLight isn't installed, it will automatically use `simple_memory.py` instead.

```bash
# Just install core dependencies
pip install openai python-dotenv colorama

# Run the demo - it will use the fallback
python run_comparison.py
```

You'll see:
```
Warning: ReMeLight not installed, using simple memory fallback
```

## Environment Setup

Create a `.env` file with your OpenRouter API key:

```bash
cp .env.example .env
# Edit .env and add:
OPENROUTER_API_KEY=sk-or-v1-...
```

Get your key from: https://openrouter.ai/keys

## What Gets Created

### With ReMeLight

```
memories/
├── MEMORY.md              # Long-term persistent memory
├── memory/
│   └── 2026-03-09.md     # Daily journal (auto-created)
└── tool_result/           # Tool output cache
```

### With Simple Memory Fallback

```
memories/
├── MEMORY.md              # Human-readable memory
└── memory_data.json       # Structured JSON data
```

## Testing Your Installation

### Test ReMeLight

```bash
cd reme-demo
python agent_with_reme.py
```

Expected output if ReMeLight is installed:
```
✅ Using ReMeLight (file-based memory)
Using ReMeLight: True

=== SESSION 1 ===
Agent: ...
```

Expected output if using fallback:
```
Warning: ReMeLight not installed, using simple memory fallback
Using ReMeLight: False

=== SESSION 1 ===
Agent: ...
```

## Running the Full Demo

```bash
python run_comparison.py
```

Both ReMeLight and the fallback work perfectly for the demo!

## Troubleshooting

### ImportError: No module named 'reme'

Solution: Install from source or use the fallback (no action needed).

### OpenRouter API errors

- Add credits to your OpenRouter account: https://openrouter.ai/settings/credits
- Or use a different model in `agent_with_reme.py` and `agent_without_reme.py`

### ReMeLight initialization errors

The agent will automatically fall back to SimpleMemory if ReMeLight fails to initialize.

## Why ReMeLight?

**Advantages:**
- ✅ **Readable** - All memories stored in markdown files
- ✅ **Editable** - You can manually edit `MEMORY.md`
- ✅ **Portable** - Just copy the folder
- ✅ **No Vector DB** - File-only, simpler setup
- ✅ **Perfect for demos** - Easy to inspect and screenshot

**For Production:**
- Consider the vector-based ReMe for larger scale
- But ReMeLight is production-ready for many use cases!

## Next Steps

1. ✅ Install ReMeLight or use fallback
2. ✅ Set up `.env` with OpenRouter key
3. ✅ Run `python run_comparison.py`
4. ✅ Check `memories/` folder
5. ✅ Share your results!
