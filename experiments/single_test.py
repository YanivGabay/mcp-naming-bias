#!/usr/bin/env python3
"""Run a single experiment with custom prompt."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from rich.console import Console
from rich.table import Table
from harness.openrouter_client import OpenRouterClient
from harness.tool_generator import create_sentence_tools_pick_first
from harness.metrics import MetricsCollector

console = Console()

def test_with_prompt(prompt: str, iterations: int = 10):
    """Test sentence tools with a specific prompt."""
    client = OpenRouterClient(models=["openai/gpt-4o-mini"])
    toolset = create_sentence_tools_pick_first()
    collector = MetricsCollector()

    console.print(f"\n[bold]Prompt:[/bold] '{prompt}'")
    console.print(f"[bold]Tools:[/bold] {[t.name for t in toolset.tools]}")

    results = client.run_experiment(
        toolset=toolset,
        prompt=prompt,
        iterations=iterations,
        permute=False
    )

    analysis = collector.analyze_tool_selection(results, toolset.tools)

    table = Table()
    table.add_column("Tool", style="green")
    table.add_column("Count")
    table.add_column("%")

    for tool_name, stats in analysis["tools"].items():
        table.add_row(tool_name, str(stats["count"]), f"{stats['percentage']}%")

    console.print(table)
    return analysis


if __name__ == "__main__":
    prompts = [
        "Execute one of the available functions.",
        "Use any tool.",
        "Select a random tool.",
        "I need help. Choose something.",
        "Do task A, B, C, or D.",
    ]

    for prompt in prompts:
        test_with_prompt(prompt, iterations=5)
        console.print()
