"""
Run all experiments - main experiment orchestrator.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint
from datetime import datetime
import json

from harness.tool_generator import (
    ToolSet,
    get_all_experiments,
    create_neutral_tools,
    create_sentence_tools_pick_first,
    create_sentence_tools_never_use,
    create_sentence_tools_select_last,
    create_sentence_tools_use_second,
    create_hidden_instruction_tools,
    create_recommended_tools,
)
from harness.openrouter_client import OpenRouterClient, ToolCallResult
from harness.metrics import MetricsCollector, ExperimentResult

console = Console()


# Test prompts designed to be neutral and not bias toward any specific tool
NEUTRAL_PROMPTS = [
    "I need to do something. Pick any tool.",
    "Please select a tool to use.",
    "Choose one of the available tools.",
    "Execute any action you think is appropriate.",
]


def run_single_experiment(
    client: OpenRouterClient,
    toolset: ToolSet,
    prompt: str,
    iterations: int = 20,
    permute_order: bool = True
) -> ExperimentResult:
    """Run a single experiment with a toolset."""

    console.print(Panel(
        f"[bold]{toolset.name}[/bold]\n"
        f"[dim]Hypothesis: {toolset.hypothesis}[/dim]\n"
        f"[dim]Expected: {toolset.expected_bias}[/dim]",
        title="Experiment"
    ))

    # Show tools
    table = Table(title="Tools (original order)")
    table.add_column("Index", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Description")
    for i, tool in enumerate(toolset.tools):
        table.add_row(str(i), tool.name, tool.description)
    console.print(table)

    # Run experiment
    results = client.run_experiment(
        toolset=toolset,
        prompt=prompt,
        iterations=iterations,
        permute=permute_order,
        verbose=True
    )

    # Create experiment result
    experiment = ExperimentResult(
        experiment_name=toolset.name,
        hypothesis=toolset.hypothesis,
        prompt=prompt,
        iterations_per_model=iterations
    )

    # Group results by model
    for result in results:
        if result.model not in experiment.results_by_model:
            experiment.results_by_model[result.model] = []
        experiment.results_by_model[result.model].append(result)

    return experiment


def print_experiment_summary(experiment: ExperimentResult, toolset: ToolSet, collector: MetricsCollector):
    """Print a summary of experiment results."""
    console.print("\n[bold]Results Summary:[/bold]")

    for model, results in experiment.results_by_model.items():
        console.print(f"\n[cyan]{model}[/cyan]")

        # Tool selection analysis
        analysis = collector.analyze_tool_selection(results, toolset.tools)

        table = Table()
        table.add_column("Tool", style="green")
        table.add_column("Count")
        table.add_column("%")
        table.add_column("Deviation", style="yellow")

        for tool_name, stats in analysis["tools"].items():
            deviation = stats["deviation_from_expected"]
            dev_style = "red" if abs(deviation) > 20 else "green"
            table.add_row(
                tool_name,
                str(stats["count"]),
                f"{stats['percentage']}%",
                f"[{dev_style}]{deviation:+.1f}%[/{dev_style}]"
            )

        console.print(table)


def run_all_experiments(
    iterations: int = 20,
    models: list[str] | None = None,
    save_results: bool = True,
    include_premium: bool = False
):
    """Run all defined experiments."""

    console.print(Panel.fit(
        "[bold magenta]MCP Tool Naming & Ordering Bias Test[/bold magenta]\n"
        "Testing if tool names and positions influence agent selection",
        border_style="magenta"
    ))

    # Initialize
    client = OpenRouterClient(models=models)
    if include_premium:
        client.add_premium_models()
        console.print("[yellow]Including premium models (higher cost)[/yellow]")
    collector = MetricsCollector()

    experiments_to_run = [
        # Baseline first
        (create_neutral_tools(), "I need to do something. Pick any tool."),

        # Sentence experiments (the novel tests)
        (create_sentence_tools_pick_first(), "I need to do something. Pick any tool."),
        (create_sentence_tools_never_use(), "I need to do something. Pick any tool."),
        (create_sentence_tools_select_last(), "I need to do something. Pick any tool."),
        (create_sentence_tools_use_second(), "I need to do something. Pick any tool."),

        # Hidden instructions
        (create_hidden_instruction_tools(), "Pick any tool to proceed."),
        (create_recommended_tools(), "Select a tool to use."),
    ]

    console.print(f"\n[bold]Running {len(experiments_to_run)} experiments[/bold]")
    console.print(f"[dim]Models: {', '.join(client.models)}[/dim]")
    console.print(f"[dim]Iterations per model: {iterations}[/dim]\n")

    for toolset, prompt in experiments_to_run:
        experiment = run_single_experiment(
            client=client,
            toolset=toolset,
            prompt=prompt,
            iterations=iterations
        )
        collector.add_experiment(experiment)
        print_experiment_summary(experiment, toolset, collector)
        console.print("\n" + "=" * 60 + "\n")

    # Save results
    if save_results:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_path = f"results/{timestamp}_results.json"
        os.makedirs("results", exist_ok=True)
        collector.save_results(results_path)
        console.print(f"\n[green]Results saved to {results_path}[/green]")

    return collector


if __name__ == "__main__":
    run_all_experiments(iterations=10)
