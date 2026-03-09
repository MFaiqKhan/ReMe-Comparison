"""Quick test to verify ReMeLight memory saving works"""
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def test_reme_memory():
    """Test that memory is properly saved with Msg objects"""
    from reme.reme_light import ReMeLight
    from agentscope.message import Msg

    print("✅ Imports successful")

    # Initialize ReMeLight
    memory = ReMeLight(
        working_dir="./test_memories",
        default_as_llm_config={
            "backend": "openai",
            "model_name": "arcee-ai/trinity-large-preview:free",
            "api_key": os.getenv("OPENROUTER_API_KEY"),
            "base_url": "https://openrouter.ai/api/v1"
        },
        default_file_store_config={
            "fts_enabled": True,
            "vector_enabled": False
        }
    )

    print("✅ ReMeLight initialized")

    await memory.start()
    print("✅ ReMeLight started")

    # Create test messages with Msg objects
    messages = [
        Msg(name="user", content="Hi! I'm Sarah. I prefer golang and work in fintech.", role="user"),
        Msg(name="assistant", content="Nice to meet you Sarah!", role="assistant")
    ]

    print("✅ Messages created")
    print(f"   Message 1: name={messages[0].name}, role={messages[0].role}, has timestamp={hasattr(messages[0], 'timestamp')}")
    print(f"   Message 2: name={messages[1].name}, role={messages[1].role}, has timestamp={hasattr(messages[1], 'timestamp')}")

    # Submit summary task
    memory.add_async_summary_task(messages=messages)
    print("✅ Summary task submitted")

    # Wait for task to complete
    print("⏳ Waiting for summary task to complete...")
    await memory.await_summary_tasks()
    print("✅ Summary task completed")

    # Close
    await memory.close()
    print("✅ ReMeLight closed")

    # Check if memory files were created
    from pathlib import Path
    memory_dir = Path("./test_memories/memory")
    if memory_dir.exists():
        files = list(memory_dir.glob("*.md"))
        if files:
            print(f"✅ Memory files created: {len(files)} files")
            for f in files:
                print(f"   - {f.name}")
                content = f.read_text()[:200]
                print(f"     Preview: {content}...")
        else:
            print("❌ No memory files created")
    else:
        print("❌ Memory directory not created")

if __name__ == "__main__":
    asyncio.run(test_reme_memory())
