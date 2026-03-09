# ReMe Before/After Demo

**Proof of concept:** Compare AI agents with and without persistent memory using OpenRouter and ReMeLight.

This demo runs the same conversation scenarios with two agents:
- **Agent A:** No memory (baseline) - forgets everything between sessions ❌
- **Agent B:** With [ReMeLight](https://github.com/agentscope-ai/ReMe) memory - remembers across sessions ✅

**Tech Stack:**
- OpenRouter (multi-model API access)
- ReMeLight (file-based memory system)
- OpenAI SDK (OpenRouter compatible)
- Fallback: SimpleMemory (if ReMeLight not installed)

## Quick Start

### 1. Setup Environment

```bash
# Clone or navigate to this directory
cd reme-demo

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your OpenRouter API key
# Get your key from: https://openrouter.ai/keys
```

Your `.env` file should look like:

```env
OPENROUTER_API_KEY=sk-or-v1-...
```

### 3. Run the Demo

```bash
python run_comparison.py
```

This will:

1. Run both agents through 4 test scenarios
2. Show real-time responses in the terminal (with colors!)
3. Generate a detailed comparison report in `results/`
4. Create memory files in `memories/` (ReMe agent only)
5. Use OpenRouter to access Claude 3.5 Sonnet

## What to Expect

### Session 1: Introduction
**User:** "Hi! I'm Sarah. I prefer Python over JavaScript, and I work in fintech."

Both agents respond normally. This establishes baseline information.

### Session 2: Code Request (New Session Starts)
**User:** "Can you show me a code example?"

- ❌ **Agent WITHOUT ReMe:** Asks "What language do you prefer?" (forgot!)
- ✅ **Agent WITH ReMe:** Provides Python example immediately (remembered!)

### Session 3: Memory Recall Test
**User:** "What industry did I say I work in?"

- ❌ **Agent WITHOUT ReMe:** "I don't have that information"
- ✅ **Agent WITH ReMe:** "You work in fintech"

### Session 4: Context Application
**User:** "Can you suggest a project idea?"

- ❌ **Agent WITHOUT ReMe:** Generic suggestions
- ✅ **Agent WITH ReMe:** Personalized Python fintech project

## Project Structure

```
reme-demo/
├── .env.example              # API key template
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── agent_without_reme.py     # Baseline agent (no memory)
├── agent_with_reme.py        # ReMe-powered agent
├── simple_memory.py          # Fallback memory system
├── demo_scenario.py          # Test scenarios
├── run_comparison.py         # Main runner script
├── results/
│   └── comparison_report.md  # Generated comparison
└── memories/                 # ReMe memory storage (created on first run)
    ├── MEMORY.md             # Persistent memory file (if using fallback)
    └── reme_db/              # ReMe database (if using ReMe)
```

## Output Files

After running the demo, check:

1. **Terminal output** - Real-time colored comparison
2. **`results/comparison_report.md`** - Detailed side-by-side comparison
3. **`memories/MEMORY.md`** - What ReMe remembered (fascinating to read!)

## Running Individual Agents

You can also test each agent separately:

```bash
# Test baseline agent (no memory)
python agent_without_reme.py

# Test ReMe agent (with memory)
python agent_with_reme.py
```

## How It Works

### Agent WITHOUT Memory

```python
from openai import OpenAI

class SimpleAgent:
    def __init__(self):
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY")
        )
        self.messages = []  # Temporary storage
        self.model = "anthropic/claude-3.5-sonnet"

    def chat(self, user_input):
        # Call OpenRouter API (OpenAI-compatible)
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.messages,
            max_tokens=1024
        )
        # No persistence!

    def reset(self):
        self.messages = []  # Everything lost
```

### Agent WITH ReMe

```python
from reme import ReMe
from openai import OpenAI

class ReMeAgent:
    def __init__(self, memory_dir="./memories"):
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY")
        )
        self.model = "anthropic/claude-3.5-sonnet"

        # Initialize ReMe with OpenRouter client
        self.memory = ReMe(
            memory_dir=memory_dir,
            client=self.client,
            model=self.model
        )

    def chat(self, user_input):
        # 1. Retrieve relevant memories from ReMe
        memory_context = self.memory.retrieve(user_input, top_k=5)

        # 2. Add memory context to system prompt
        # 3. Call OpenRouter API with context
        # 4. Save conversation to ReMe
        self.memory.add(
            content=f"User: {user_input}\nAssistant: {response}",
            metadata={"type": "conversation"}
        )
        # Return context-aware response
```

## Key Differences

| Feature | Without ReMe | With ReMe |
|---------|--------------|-----------|
| **Memory Persistence** | ❌ Lost on reset | ✅ Persists to files |
| **Context Retrieval** | ❌ None | ✅ Automatic search |
| **Personalization** | ❌ Starts fresh | ✅ Remembers preferences |
| **Token Efficiency** | ❌ Re-explains context | ✅ Compressed memory |

## Use Cases for ReMe

This demo proves ReMe's value for:

- Personal AI assistants
- Customer support bots
- Project-specific coding assistants
- Long-running conversations
- Multi-session interactions

## Why OpenRouter?

- **Multi-Model Access:** Access Claude, GPT-4, and 100+ models through one API
- **OpenAI-Compatible:** Use familiar OpenAI SDK syntax
- **Cost-Effective:** Pay-per-use pricing with free tier options
- **No Vendor Lock-in:** Easy to switch models

## Troubleshooting

### "reme not found" or import errors

```bash
pip install -r requirements.txt
# or specifically:
pip install reme-ai openai python-dotenv colorama
```

### "OPENROUTER_API_KEY not found"

Make sure your `.env` file exists and contains your OpenRouter API key:

```bash
cp .env.example .env
# Edit .env and add: OPENROUTER_API_KEY=sk-or-v1-...
```

Get your key from: https://openrouter.ai/keys

### ReMe memory not saving

Check that the `memories/` directory has write permissions. If using the real ReMe library, it will create a `reme_db/` subfolder.

### OpenRouter rate limits

If you hit rate limits, you can:
- Wait a few seconds and retry
- Switch to a different model in the code
- Upgrade your OpenRouter plan

## For LinkedIn Post

After running the demo, you'll have:
- ✅ Side-by-side comparison table
- ✅ Memory file screenshot (`memories/MEMORY.md`)
- ✅ Terminal output with clear before/after
- ✅ Proof of concept code

Perfect for showing ReMe's value!

## Next Steps

1. Run the demo with `python run_comparison.py`
2. Check the generated `results/comparison_report.md`
3. Inspect `memories/MEMORY.md` to see what was remembered
4. Try modifying `demo_scenario.py` with your own test cases
5. Share your results!

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│  Agent WITHOUT Memory                                    │
│  ┌──────────────┐        ┌──────────────┐              │
│  │ User Input   │───────▶│ OpenRouter   │              │
│  └──────────────┘        │ (Claude 3.5) │              │
│  ┌──────────────┐        └──────────────┘              │
│  │ Response     │◀────────────────────────              │
│  └──────────────┘                                       │
│  No persistence - context lost on reset                 │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  Agent WITH ReMe                                         │
│  ┌──────────────┐        ┌──────────────┐              │
│  │ User Input   │───────▶│ ReMe Memory  │              │
│  └──────────────┘        │ (retrieve)   │              │
│         │                └──────────────┘              │
│         │                        │                      │
│         │                ┌──────────────┐              │
│         └───────────────▶│ OpenRouter   │              │
│                          │ (Claude 3.5) │              │
│  ┌──────────────┐        └──────────────┘              │
│  │ Response     │◀────────────────────────              │
│  └──────────────┘                │                      │
│         │                ┌──────────────┐              │
│         └───────────────▶│ ReMe Memory  │              │
│                          │ (save)       │              │
│                          └──────────────┘              │
│  Persistent memory - context preserved                  │
└─────────────────────────────────────────────────────────┘
```

## License

MIT - Feel free to use this demo for your own projects

## Credits

Built to demonstrate [ReMe](https://github.com/agentscope-ai/ReMe) memory capabilities with OpenRouter.
