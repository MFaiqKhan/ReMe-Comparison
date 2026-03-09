"""Initialize ReMeLight memory structure"""
from pathlib import Path
from datetime import datetime

# Create memory directory structure
memory_dir = Path("./memories")
memory_dir.mkdir(exist_ok=True)

daily_memory_dir = memory_dir / "memory"
daily_memory_dir.mkdir(exist_ok=True)

# Create today's memory file
today = datetime.now().strftime("%Y-%m-%d")
today_file = daily_memory_dir / f"{today}.md"

if not today_file.exists():
    today_file.write_text(f"""# Memory Log - {today}

## Conversations

""")
    print(f"✅ Created initial memory file: {today_file}")
else:
    print(f"ℹ️  Memory file already exists: {today_file}")
