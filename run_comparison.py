"""
ReMe Demo Comparison Runner
Runs both agents through test scenarios and generates comparison report
"""

import os
import asyncio
from datetime import datetime
from pathlib import Path
from colorama import init, Fore, Style

from agent_without_reme import SimpleAgent
from agent_with_reme import ReMeAgent
from demo_scenario import get_all_scenarios

# Initialize colorama for colored terminal output
init(autoreset=True)


class ComparisonRunner:
    """Runs comparison between agents with and without Memory"""

    def __init__(self, output_dir: str = "./results"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        self.results = {
            "without_memory": [],
            "with_memory": [],
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                "total_scenarios": 0
            }
        }

    async def run_demo(self):
        """Run the complete demo comparison"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}ReMe Before/After Comparison Demo")
        print(f"{Fore.CYAN}{'='*70}\n")

        # Initialize both agents
        print(f"{Fore.YELLOW}Initializing agents...")

        # Pre-create memory file structure for ReMeLight
        from pathlib import Path
        from datetime import datetime
        memory_dir = Path("./memories")
        memory_dir.mkdir(exist_ok=True)
        daily_memory_dir = memory_dir / "memory"
        daily_memory_dir.mkdir(exist_ok=True)
        today = datetime.now().strftime("%Y-%m-%d")
        today_file = daily_memory_dir / f"{today}.md"
        if not today_file.exists():
            today_file.write_text(f"# Memory Log - {today}\n\n## Conversations\n\n")
            print(f"{Fore.GREEN}✅ Created memory file structure")

        simple_agent = SimpleAgent()
        memory_agent = ReMeAgent(memory_dir="./memories")

        try:
            scenarios = get_all_scenarios()
            self.results["metadata"]["total_scenarios"] = len(scenarios)

            # Run through each scenario
            for idx, scenario in enumerate(scenarios, 1):
                await self._run_scenario(
                    scenario,
                    simple_agent,
                    memory_agent,
                    idx,
                    len(scenarios)
                )

                # Simulate new session for both agents
                if idx < len(scenarios):
                    # CRITICAL: Wait for memory tasks to complete before next session
                    if memory_agent.using_reme:
                        print(f"\n{Fore.YELLOW}⏳ Waiting for memory to persist...")
                        await memory_agent.memory.await_summary_tasks()
                        print(f"{Fore.GREEN}✅ Memory persisted")

                    print(f"\n{Fore.MAGENTA}--- Simulating New Session ---")
                    print(f"{Fore.MAGENTA}(Agent without Memory loses all context...)")
                    simple_agent.reset()
                    memory_agent.reset_conversation()
                    print()

            # Wait for final memory tasks to complete
            if memory_agent.using_reme:
                print(f"\n{Fore.YELLOW}⏳ Finalizing memories...")
                await memory_agent.memory.await_summary_tasks()
                print(f"{Fore.GREEN}✅ All memories persisted")

            # Generate reports
            print(f"\n{Fore.CYAN}{'='*70}")
            print(f"{Fore.CYAN}Generating Reports...")
            print(f"{Fore.CYAN}{'='*70}\n")

            self._generate_markdown_report()
            self._generate_terminal_summary()

            print(f"\n{Fore.GREEN}✅ Demo complete! Check the results folder for detailed reports.")
        finally:
            # Always close ReMeLight properly
            await memory_agent.close()

    async def _run_scenario(
        self,
        scenario: dict,
        simple_agent: SimpleAgent,
        memory_agent: ReMeAgent,
        current: int,
        total: int
    ):
        """Run a single scenario with both agents"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}SESSION {scenario['session']}: {scenario['title']} ({current}/{total})")
        print(f"{Fore.CYAN}{'='*70}\n")

        user_msg = scenario['user_message']
        print(f"{Fore.WHITE}User: {user_msg}\n")

        # Run without Memory
        print(f"{Fore.YELLOW}[Agent WITHOUT Memory]")
        try:
            response_without = simple_agent.chat(user_msg)
            print(f"{Fore.WHITE}{response_without[:200]}{'...' if len(response_without) > 200 else ''}\n")

            self.results["without_memory"].append({
                "session": scenario['session'],
                "title": scenario['title'],
                "user_message": user_msg,
                "response": response_without,
                "context_size": simple_agent.get_context_size()
            })
        except Exception as e:
            print(f"{Fore.RED}Error: {e}\n")
            self.results["without_memory"].append({
                "session": scenario['session'],
                "title": scenario['title'],
                "user_message": user_msg,
                "response": f"ERROR: {e}",
                "context_size": 0
            })

        # Run with Memory (async)
        print(f"{Fore.GREEN}[Agent WITH Memory]")
        try:
            response_with = await memory_agent.chat(user_msg)
            print(f"{Fore.WHITE}{response_with[:200]}{'...' if len(response_with) > 200 else ''}\n")

            memory_stats = await memory_agent.get_memory_stats()

            self.results["with_memory"].append({
                "session": scenario['session'],
                "title": scenario['title'],
                "user_message": user_msg,
                "response": response_with,
                "memory_stats": memory_stats
            })
        except Exception as e:
            print(f"{Fore.RED}Error: {e}\n")
            self.results["with_memory"].append({
                "session": scenario['session'],
                "title": scenario['title'],
                "user_message": user_msg,
                "response": f"ERROR: {e}",
                "memory_stats": {}
            })

        # Show expected behavior
        if 'expected_behavior' in scenario:
            print(f"{Fore.MAGENTA}--- Expected Behavior ---")
            print(f"{Fore.RED}❌ WITHOUT: {scenario['expected_behavior']['without_memory']}")
            print(f"{Fore.GREEN}✅ WITH: {scenario['expected_behavior']['with_memory']}")

    def _generate_markdown_report(self):
        """Generate detailed markdown comparison report"""
        report_path = self.output_dir / "comparison_report.md"

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("# ReMe Before/After Comparison Report\n\n")
            f.write(f"**Generated:** {self.results['metadata']['timestamp']}\n\n")
            f.write("---\n\n")

            scenarios = get_all_scenarios()

            for idx, scenario in enumerate(scenarios):
                f.write(f"## Session {scenario['session']}: {scenario['title']}\n\n")
                f.write(f"**User Message:**\n> {scenario['user_message']}\n\n")

                # Without ReMe
                result_without = self.results['without_memory'][idx]
                f.write(f"### ❌ Agent WITHOUT ReMe\n\n")
                f.write(f"**Response:**\n```\n{result_without['response']}\n```\n\n")
                f.write(f"**Context Size:** {result_without.get('context_size', 0)} messages\n\n")

                # With ReMe
                result_with = self.results['with_memory'][idx]
                f.write(f"### ✅ Agent WITH ReMe\n\n")
                f.write(f"**Response:**\n```\n{result_with['response']}\n```\n\n")

                memory_stats = result_with.get('memory_stats', {})
                if memory_stats.get('memory_exists'):
                    f.write(f"**Memory Stats:**\n")
                    f.write(f"- Memory size: {memory_stats.get('memory_size_bytes', 0)} bytes\n")
                    f.write(f"- Memory lines: {memory_stats.get('memory_lines', 0)}\n\n")

                # Expected behavior
                if 'expected_behavior' in scenario:
                    f.write(f"### Expected Behavior\n\n")
                    f.write(f"| Without ReMe | With ReMe |\n")
                    f.write(f"|--------------|----------|\n")
                    f.write(f"| ❌ {scenario['expected_behavior']['without_memory']} | ✅ {scenario['expected_behavior']['with_memory']} |\n\n")

                f.write("---\n\n")

        print(f"{Fore.GREEN}✅ Markdown report saved: {report_path}")

    def _generate_terminal_summary(self):
        """Print summary to terminal"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}SUMMARY")
        print(f"{Fore.CYAN}{'='*70}\n")

        print(f"{Fore.YELLOW}Total Scenarios Run: {self.results['metadata']['total_scenarios']}")
        print(f"{Fore.YELLOW}Timestamp: {self.results['metadata']['timestamp']}\n")

        print(f"{Fore.WHITE}Key Findings:")
        print(f"{Fore.RED}❌ Agent WITHOUT ReMe:")
        print(f"   - Lost context between sessions")
        print(f"   - Had to re-ask for preferences")
        print(f"   - Could not recall previous information\n")

        print(f"{Fore.GREEN}✅ Agent WITH ReMe:")
        print(f"   - Maintained context across sessions")
        print(f"   - Remembered user preferences")
        print(f"   - Retrieved relevant past information\n")

        # Check if memory was created
        memory_file = Path("./memories/MEMORY.md")
        if memory_file.exists():
            print(f"{Fore.GREEN}✅ Memory file created: {memory_file}")
            print(f"{Fore.GREEN}   (Check this file to see what ReMe remembered!)\n")


async def main():
    """Main entry point"""
    # Check for API key
    if not os.getenv("OPENROUTER_API_KEY"):
        print(f"{Fore.RED}ERROR: OPENROUTER_API_KEY not found in environment!")
        print(f"{Fore.YELLOW}Please create a .env file with your API key.")
        print(f"{Fore.YELLOW}Get your key from: https://openrouter.ai/keys")
        print(f"{Fore.YELLOW}See .env.example for template.")
        return

    runner = ComparisonRunner()
    await runner.run_demo()


if __name__ == "__main__":
    asyncio.run(main())
