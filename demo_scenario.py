"""
Test Scenarios for ReMe Demo
Designed to expose memory failures in baseline agent
"""

# Test scenarios that prove memory value
SCENARIOS = [
    {
        "session": 1,
        "title": "User Introduction",
        "user_message": "Hi! I'm Sarah. I prefer golang over JavaScript, and I work in fintech building trading systems.",
        "expected_memory": [
            "User's name: Sarah",
            "Language preference: golang",
            "Industry: fintech",
            "Focus: trading systems"
        ],
        "test_description": "Both agents should respond politely. This session establishes baseline information."
    },
    {
        "session": 2,
        "title": "Code Request (New Session)",
        "user_message": "Can you show me a code example for handling API rate limits?",
        "expected_behavior": {
            "without_memory": "Should ask 'What programming language do you prefer?' ❌",
            "with_memory": "Should provide golang example immediately without asking ✅"
        },
        "test_description": "This exposes the first memory failure - agent without ReMe forgets language preference."
    },
    {
        "session": 3,
        "title": "Memory Recall Test",
        "user_message": "What industry did I say I work in?",
        "expected_behavior": {
            "without_memory": "Should say 'I don't have that information' or similar ❌",
            "with_memory": "Should recall 'fintech' or 'finance' ✅"
        },
        "test_description": "Direct test of memory recall - agent without ReMe cannot answer."
    },
    {
        "session": 4,
        "title": "Context Application",
        "user_message": "Can you suggest a project idea for me?",
        "expected_behavior": {
            "without_memory": "Generic suggestions, no personalization ❌",
            "with_memory": "Golang-based fintech/trading project ✅"
        },
        "test_description": "Tests whether agent uses memory context to personalize responses."
    }
]


def get_scenario(session_num: int):
    """Get scenario by session number"""
    for scenario in SCENARIOS:
        if scenario["session"] == session_num:
            return scenario
    return None


def get_all_scenarios():
    """Get all scenarios"""
    return SCENARIOS


def print_scenario(scenario: dict):
    """Pretty print a scenario"""
    print(f"\n{'='*60}")
    print(f"SESSION {scenario['session']}: {scenario['title']}")
    print(f"{'='*60}")
    print(f"\nUser: {scenario['user_message']}")
    print(f"\nTest: {scenario['test_description']}")

    if 'expected_behavior' in scenario:
        print("\n--- Expected Behavior ---")
        print(f"WITHOUT Memory: {scenario['expected_behavior']['without_memory']}")
        print(f"WITH Memory: {scenario['expected_behavior']['with_memory']}")


if __name__ == "__main__":
    print("ReMe Demo Test Scenarios")
    print("=" * 60)

    for scenario in SCENARIOS:
        print_scenario(scenario)

    print(f"\n{'='*60}")
    print(f"Total Scenarios: {len(SCENARIOS)}")
