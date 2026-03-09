"""
ReMe-Powered Agent WITH Memory
- Persistent memory across sessions
- Retrieves relevant context automatically
- Stores important information in memory files
- Uses ReMe from agentscope-ai
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

# Try to import ReMeLight (file-based), fallback to simple memory if not available
try:
    from reme.reme_light import ReMeLight
    from agentscope.message import Msg
    REME_AVAILABLE = True
except ImportError:
    from simple_memory import SimpleMemory
    REME_AVAILABLE = False
    Msg = None
    print("Warning: ReMeLight not installed, using simple memory fallback")

load_dotenv()


class ReMeAgent:
    """ReMe-powered agent with persistent memory"""

    def __init__(self, memory_dir: str = "./memories"):
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY")
        )
        self.model = "arcee-ai/trinity-large-preview:free"
        self.memory_dir = memory_dir
        self.memory = None
        self.using_reme = False

        # Initialize ReMeLight or fallback memory system
        if REME_AVAILABLE:
            try:
                # ReMeLight needs LLM config
                # AgentScope's OpenAIChatModel uses client_kwargs for base_url
                self.memory = ReMeLight(
                    working_dir=memory_dir,
                    default_as_llm_config={
                        "backend": "openai",
                        "model_name": self.model,
                        "api_key": os.getenv("OPENROUTER_API_KEY"),
                        "client_kwargs": {
                            "base_url": "https://openrouter.ai/api/v1"
                        }
                    },
                    default_file_store_config={
                        "fts_enabled": True,
                        "vector_enabled": False  # File-only, no vectors
                    }
                )
                self.using_reme = True
                print("✅ Using ReMeLight (file-based memory)")
            except Exception as e:
                print(f"Warning: Could not initialize ReMeLight: {e}")
                print("Falling back to SimpleMemory")
                self.memory = SimpleMemory(memory_dir=memory_dir)
                self.using_reme = False
        else:
            self.memory = SimpleMemory(memory_dir=memory_dir)
            self.using_reme = False

        self.messages = []
        self._initialized = False

    async def chat(self, user_input: str) -> str:
        """
        Chat with the agent (with persistent memory)

        Args:
            user_input: User's message

        Returns:
            Agent's response
        """
        # Initialize ReMeLight if needed
        if self.using_reme and not self._initialized:
            await self.memory.start()
            self._initialized = True

        # Step 1: Retrieve memory context
        try:
            if self.using_reme:
                # ReMeLight API - search memories
                memory_context = await self._get_reme_context(user_input)
            else:
                # Fallback simple memory
                memory_context = self.memory.get_memory_context()
        except Exception as e:
            print(f"Warning: Error retrieving memory context: {e}")
            memory_context = "No previous memories found."

        # Step 2: Build messages with memory as system message
        messages = [
            {
                "role": "system",
                "content": self._build_system_prompt(memory_context)
            }
        ]

        # Step 3: Add conversation history
        messages.extend(self.messages)

        # Step 4: Add current user message
        messages.append({
            "role": "user",
            "content": user_input
        })

        # Step 5: Call OpenRouter API
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=300
        )

        # Extract response with safety check
        if not response.choices or len(response.choices) == 0:
            raise ValueError(f"No response choices from API. Response: {response}")

        # Get message content - handle reasoning models that put content in 'reasoning' field
        message = response.choices[0].message
        assistant_message = message.content

        # Some models (like stepfun with reasoning) return content=None but have 'reasoning' field
        if not assistant_message and hasattr(message, 'reasoning') and message.reasoning:
            assistant_message = message.reasoning
            print(f"Note: Using reasoning output instead of content")

        if not assistant_message:
            raise ValueError(f"Empty message content from API. Response: {response}")

        # Step 6: Add to conversation history
        self.messages.append({
            "role": "user",
            "content": user_input
        })
        self.messages.append({
            "role": "assistant",
            "content": assistant_message
        })

        # Step 7: Save important information to memory
        if self.using_reme:
            await self._save_to_reme(user_input, assistant_message)
        else:
            self.memory.extract_and_save(user_input, assistant_message)

        return assistant_message

    async def _get_reme_context(self, query: str) -> str:
        """Get relevant context from ReMeLight (async)"""
        try:
            # ReMeLight uses memory_search() for semantic retrieval
            search_results = await self.memory.memory_search(
                query=query,
                max_results=5
            )

            # DEBUG: Print what we got
            print(f"  🔍 Search query: '{query}'")
            print(f"  📦 Search results type: {type(search_results)}")
            print(f"  📦 Search results: {search_results}")

            # ToolResponse object - extract actual results
            if hasattr(search_results, 'content'):
                # ToolResponse has content attribute
                search_data = search_results.content
                print(f"  📄 Extracted content: {search_data}")
            else:
                search_data = search_results

            if search_data:
                # Format search results into readable context
                context_parts = []

                # Handle list of results from ReMeLight
                if isinstance(search_data, list):
                    import json
                    for result in search_data[:3]:  # Top 3 results
                        # ReMeLight returns: [{'type': 'text', 'text': '[JSON array]'}]
                        if isinstance(result, dict) and 'text' in result:
                            try:
                                # Parse the JSON string
                                parsed_results = json.loads(result['text'])
                                # Extract snippets from parsed results
                                for item in parsed_results:
                                    if isinstance(item, dict) and 'snippet' in item:
                                        context_parts.append(item['snippet'])
                                        print(f"  📝 Added snippet from score={item.get('score', 0)}")
                            except json.JSONDecodeError as e:
                                print(f"  ⚠️  JSON parse error: {e}")
                                # Fallback: use the raw text
                                context_parts.append(result['text'])
                        elif isinstance(result, dict) and 'content' in result:
                            context_parts.append(result['content'])
                        elif isinstance(result, str):
                            context_parts.append(result)
                # Handle string result
                elif isinstance(search_data, str):
                    context_parts.append(search_data)

                if context_parts:
                    print(f"  ✅ Found {len(context_parts)} context parts")
                    return "\n\n".join(context_parts)
                else:
                    print(f"  ⚠️  search_data exists but no context_parts extracted")

            print(f"  ❌ No memories found")
            return "No previous memories found."
        except Exception as e:
            print(f"Warning: Error searching ReMeLight: {e}")
            import traceback
            traceback.print_exc()
            return "No previous memories found."

    async def _save_to_reme(self, user_msg: str, assistant_msg: str):
        """Save conversation to ReMeLight (async)"""
        try:
            # ReMeLight expects Msg objects from agentscope.message
            # Msg requires: name, content, role, and optionally timestamp
            conversation_messages = [
                Msg(name="user", content=user_msg, role="user"),
                Msg(name="assistant", content=assistant_msg, role="assistant")
            ]

            # Submit summary task asynchronously (non-blocking)
            self.memory.add_async_summary_task(messages=conversation_messages)
        except Exception as e:
            print(f"Warning: Error saving to ReMeLight: {e}")

    def _build_system_prompt(self, memory_context: str) -> str:
        """Build system prompt with memory context"""
        return f"""You are a helpful AI assistant with memory.

## YOUR MEMORY:
{memory_context}

Use the information from your memory to provide personalized, context-aware responses.
If you remember something about the user, use it naturally in conversation.
"""

    def reset_conversation(self):
        """Reset conversation history (but keep memories!)"""
        self.messages = []

    async def get_memory_stats(self) -> dict:
        """Get statistics about stored memories"""
        if self.using_reme:
            try:
                # ReMeLight stores in working_dir/memory/ and MEMORY.md
                from pathlib import Path

                memory_dir = Path(self.memory_dir)
                memory_file = memory_dir / "MEMORY.md"
                daily_dir = memory_dir / "memory"

                stats = {
                    "using_reme": True,
                    "memory_exists": False,
                    "memory_file_exists": memory_file.exists(),
                    "daily_journal_count": 0
                }

                if memory_file.exists():
                    with open(memory_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    stats["memory_exists"] = True
                    stats["memory_size_bytes"] = len(content.encode('utf-8'))
                    stats["memory_lines"] = len(content.split('\n'))

                if daily_dir.exists():
                    daily_files = list(daily_dir.glob("*.md"))
                    stats["daily_journal_count"] = len(daily_files)

                return stats
            except Exception as e:
                print(f"Warning: Error getting ReMeLight stats: {e}")
                return {"memory_exists": False, "using_reme": True}
        else:
            # Simple memory stats
            stats = self.memory.get_memory_stats()
            stats["using_reme"] = False
            return stats

    async def close(self):
        """Cleanup ReMeLight resources"""
        if self.using_reme and self._initialized:
            try:
                # Wait for async summary tasks to complete
                await self.memory.await_summary_tasks()
                # Close ReMeLight
                await self.memory.close()
                print("✅ ReMeLight closed successfully")
            except Exception as e:
                print(f"Warning: Error closing ReMeLight: {e}")


# Demo usage
import asyncio

async def main():
    agent = ReMeAgent(memory_dir="./memories")

    print(f"Using ReMeLight: {agent.using_reme}\n")

    try:
        # Session 1
        print("=== SESSION 1 ===")
        response = await agent.chat("Hi! I'm Sarah. I prefer Python over JavaScript.")
        print(f"Agent: {response}\n")

        # Simulate new session (conversation resets, but memory persists!)
        agent.reset_conversation()

        # Session 2
        print("=== SESSION 2 (NEW SESSION - Memory Persists!) ===")
        response = await agent.chat("Can you show me a code example?")
        print(f"Agent: {response}\n")
        print("^ Notice: Agent remembers Python preference!")

        # Check memory stats
        print("\n=== MEMORY STATS ===")
        print(await agent.get_memory_stats())
    finally:
        # Always close ReMeLight properly
        await agent.close()


if __name__ == "__main__":
    asyncio.run(main())
