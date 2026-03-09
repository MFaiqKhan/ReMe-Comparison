"""
Simple File-Based Memory System
A lightweight alternative to ReMe for any LLM
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict


class SimpleMemory:
    """Simple file-based memory system for LLM agents"""

    def __init__(self, memory_dir: str = "./memories"):
        self.memory_dir = Path(memory_dir)
        self.memory_dir.mkdir(exist_ok=True)
        self.memory_file = self.memory_dir / "MEMORY.md"
        self.memory_json = self.memory_dir / "memory_data.json"

        # Initialize memory file if it doesn't exist
        if not self.memory_file.exists():
            self._initialize_memory()

    def _initialize_memory(self):
        """Initialize empty memory file"""
        with open(self.memory_file, 'w', encoding='utf-8') as f:
            f.write("# Agent Memory\n\n")
            f.write(f"*Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n\n")
            f.write("## User Information\n\n")
            f.write("## Preferences\n\n")
            f.write("## Context\n\n")

        # Initialize JSON storage
        self._save_json_memory({
            "user_info": {},
            "preferences": {},
            "context": [],
            "updated_at": datetime.now().isoformat()
        })

    def _load_json_memory(self) -> Dict:
        """Load memory from JSON file"""
        if self.memory_json.exists():
            with open(self.memory_json, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "user_info": {},
            "preferences": {},
            "context": [],
            "updated_at": datetime.now().isoformat()
        }

    def _save_json_memory(self, data: Dict):
        """Save memory to JSON file"""
        data["updated_at"] = datetime.now().isoformat()
        with open(self.memory_json, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

    def extract_and_save(self, user_msg: str, assistant_msg: str):
        """
        Extract important information from conversation and save to memory

        Args:
            user_msg: User's message
            assistant_msg: Assistant's response
        """
        memory_data = self._load_json_memory()

        # Simple keyword-based extraction
        user_lower = user_msg.lower()

        # Extract name
        if "my name is" in user_lower or "i'm " in user_lower or "i am " in user_lower:
            # Try to extract name
            for phrase in ["my name is ", "i'm ", "i am "]:
                if phrase in user_lower:
                    after_phrase = user_msg.split(phrase, 1)[1].split('.')[0].split(',')[0].strip()
                    # Get first word as name
                    name = after_phrase.split()[0].strip('.,!?')
                    if len(name) > 1 and name[0].isupper():
                        memory_data["user_info"]["name"] = name
                        break

        # Extract preferences (language, technology, etc.)
        if "prefer" in user_lower or "like" in user_lower:
            if "golang" in user_lower or "go " in user_lower or user_lower.endswith("go"):
                memory_data["preferences"]["programming_language"] = "Golang"
            elif "python" in user_lower:
                memory_data["preferences"]["programming_language"] = "Python"
            elif "javascript" in user_lower:
                memory_data["preferences"]["programming_language"] = "JavaScript"
            elif "java" in user_lower and "script" not in user_lower:
                memory_data["preferences"]["programming_language"] = "Java"

        # Extract industry/domain
        for industry in ["fintech", "healthcare", "education", "ecommerce", "gaming", "finance"]:
            if industry in user_lower:
                memory_data["user_info"]["industry"] = industry
                break

        # Extract work context
        if "work in" in user_lower or "working on" in user_lower:
            # Extract context after these phrases
            for phrase in ["work in ", "working on "]:
                if phrase in user_lower:
                    context = user_msg.split(phrase, 1)[1].split('.')[0].strip()
                    if context:
                        memory_data["user_info"]["work_context"] = context
                        break

        # Add to context history (keep last 5)
        memory_data["context"].append({
            "timestamp": datetime.now().isoformat(),
            "user": user_msg[:100],  # Keep first 100 chars
            "assistant": assistant_msg[:100]
        })
        memory_data["context"] = memory_data["context"][-5:]  # Keep last 5

        # Save updated memory
        self._save_json_memory(memory_data)
        self._update_markdown_memory(memory_data)

    def _update_markdown_memory(self, memory_data: Dict):
        """Update the markdown memory file"""
        with open(self.memory_file, 'w', encoding='utf-8') as f:
            f.write("# Agent Memory\n\n")
            f.write(f"*Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n\n")

            # User Information
            f.write("## User Information\n\n")
            if memory_data["user_info"]:
                for key, value in memory_data["user_info"].items():
                    f.write(f"- **{key.replace('_', ' ').title()}:** {value}\n")
            else:
                f.write("*No user information stored yet.*\n")
            f.write("\n")

            # Preferences
            f.write("## Preferences\n\n")
            if memory_data["preferences"]:
                for key, value in memory_data["preferences"].items():
                    f.write(f"- **{key.replace('_', ' ').title()}:** {value}\n")
            else:
                f.write("*No preferences stored yet.*\n")
            f.write("\n")

            # Recent Context
            f.write("## Recent Context\n\n")
            if memory_data["context"]:
                for ctx in memory_data["context"][-3:]:  # Show last 3
                    f.write(f"- **{ctx['timestamp'][:19]}**\n")
                    f.write(f"  - User: {ctx['user']}\n")
                    f.write(f"  - Assistant: {ctx['assistant']}\n")
            else:
                f.write("*No context stored yet.*\n")

    def get_memory_context(self) -> str:
        """
        Get memory context to include in system prompt

        Returns:
            Formatted memory string
        """
        memory_data = self._load_json_memory()

        context_parts = []

        # Add user information
        if memory_data["user_info"]:
            info_str = "User Information:\n"
            for key, value in memory_data["user_info"].items():
                info_str += f"- {key.replace('_', ' ').title()}: {value}\n"
            context_parts.append(info_str)

        # Add preferences
        if memory_data["preferences"]:
            pref_str = "User Preferences:\n"
            for key, value in memory_data["preferences"].items():
                pref_str += f"- {key.replace('_', ' ').title()}: {value}\n"
            context_parts.append(pref_str)

        if context_parts:
            return "\n".join(context_parts)
        else:
            return "No previous information about the user."

    def get_memory_stats(self) -> Dict:
        """Get statistics about stored memories"""
        if self.memory_file.exists():
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                content = f.read()
            memory_data = self._load_json_memory()
            return {
                "memory_exists": True,
                "memory_size_bytes": len(content.encode('utf-8')),
                "memory_lines": len(content.split('\n')),
                "stored_facts": len(memory_data["user_info"]) + len(memory_data["preferences"]),
                "context_entries": len(memory_data["context"])
            }
        return {"memory_exists": False}

    def clear_memory(self):
        """Clear all stored memories"""
        self._initialize_memory()


# Demo usage
if __name__ == "__main__":
    memory = SimpleMemory()

    # Simulate conversations
    print("=== Testing Memory System ===\n")

    # Session 1
    user1 = "Hi! I'm Sarah. I prefer Python over JavaScript."
    assistant1 = "Nice to meet you, Sarah! I'll remember that you prefer Python."
    memory.extract_and_save(user1, assistant1)
    print(f"User: {user1}")
    print(f"Assistant: {assistant1}\n")

    # Check memory
    print("--- Memory Content ---")
    print(memory.get_memory_context())
    print()

    # Session 2
    user2 = "I work in fintech building trading systems."
    assistant2 = "That's interesting! Fintech and trading systems are exciting areas."
    memory.extract_and_save(user2, assistant2)
    print(f"User: {user2}")
    print(f"Assistant: {assistant2}\n")

    # Check updated memory
    print("--- Updated Memory ---")
    print(memory.get_memory_context())
    print()

    # Stats
    print("--- Memory Stats ---")
    print(json.dumps(memory.get_memory_stats(), indent=2))
