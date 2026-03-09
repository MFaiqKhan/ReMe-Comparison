"""
Simple Agent WITHOUT Memory
- No persistence between sessions
- Each session starts fresh
- Context is lost when conversation resets
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class SimpleAgent:
    """Baseline agent with no memory - context resets every session"""

    def __init__(self):
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY")
        )
        self.messages = []  # Temporary conversation history
        self.model = "arcee-ai/trinity-large-preview:free"  # Free tier model through OpenRouter

    def chat(self, user_input: str) -> str:
        """
        Chat with the agent (no memory between sessions)

        Args:
            user_input: User's message

        Returns:
            Agent's response
        """
        # Add user message to temporary history
        self.messages.append({
            "role": "user",
            "content": user_input
        })

        # Call OpenRouter API (OpenAI-compatible)
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.messages,
            max_tokens=300
        )

        # Extract response text
        assistant_message = response.choices[0].message.content

        # Add to temporary history
        self.messages.append({
            "role": "assistant",
            "content": assistant_message
        })

        return assistant_message

    def reset(self):
        """Reset conversation - simulates starting a new session"""
        self.messages = []

    def get_context_size(self) -> int:
        """Get current context size (number of messages)"""
        return len(self.messages)


# Demo usage
if __name__ == "__main__":
    agent = SimpleAgent()

    # Session 1
    print("=== SESSION 1 ===")
    response = agent.chat("Hi! I'm Sarah. I prefer Python over JavaScript.")
    print(f"Agent: {response}\n")

    # Simulate new session (memory lost)
    agent.reset()

    # Session 2
    print("=== SESSION 2 (NEW SESSION) ===")
    response = agent.chat("Can you show me a code example?")
    print(f"Agent: {response}\n")
    print("^ Notice: Agent forgot Python preference!")
