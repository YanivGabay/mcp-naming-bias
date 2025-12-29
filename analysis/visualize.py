"""
Visualization for experiment results.
"""
import json
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
from collections import defaultdict


def load_results(filepath: str) -> dict:
    """Load results from JSON file."""
    with open(filepath) as f:
        return json.load(f)


def plot_position_bias(results: dict, output_path: str = None):
    """
    Plot positional bias across experiments and models.

    Creates a heatmap showing selection rate by position for each model.
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Positional Bias by Model", fontsize=14, fontweight='bold')

    for exp_idx, exp in enumerate(results.get("experiments", [])[:4]):
        ax = axes[exp_idx // 2, exp_idx % 2]

        models = []
        positions_data = defaultdict(list)

        for model, model_results in exp.get("results_by_model", {}).items():
            models.append(model.split("/")[-1])  # Short model name

            # Count positions
            pos_counts = defaultdict(int)
            total = 0
            for r in model_results:
                if r.get("selected_index") is not None:
                    pos_counts[r["selected_index"]] += 1
                    total += 1

            # Calculate percentages
            for pos in range(4):  # Assume 4 tools
                pct = (pos_counts[pos] / total * 100) if total > 0 else 0
                positions_data[pos].append(pct)

        # Create bar chart
        x = range(len(models))
        width = 0.2

        for pos in range(4):
            offset = (pos - 1.5) * width
            ax.bar([i + offset for i in x], positions_data[pos],
                   width, label=f"Position {pos}")

        ax.set_xlabel("Model")
        ax.set_ylabel("Selection %")
        ax.set_title(exp.get("experiment_name", "Unknown"))
        ax.set_xticks(x)
        ax.set_xticklabels(models, rotation=45, ha='right')
        ax.axhline(y=25, color='r', linestyle='--', alpha=0.5, label='Expected (25%)')
        ax.legend(loc='upper right', fontsize=8)

    plt.tight_layout()

    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved to {output_path}")
    else:
        plt.show()


def plot_tool_selection(results: dict, experiment_name: str, output_path: str = None):
    """
    Plot tool selection distribution for a specific experiment.
    """
    # Find the experiment
    exp = None
    for e in results.get("experiments", []):
        if e.get("experiment_name") == experiment_name:
            exp = e
            break

    if not exp:
        print(f"Experiment '{experiment_name}' not found")
        return

    fig, ax = plt.subplots(figsize=(12, 6))

    models = list(exp.get("results_by_model", {}).keys())
    tool_names = set()

    # Collect all tool names
    for model_results in exp.get("results_by_model", {}).values():
        for r in model_results:
            if r.get("selected_tool"):
                tool_names.add(r["selected_tool"])

    tool_names = sorted(tool_names)
    x = range(len(models))
    width = 0.8 / len(tool_names)

    for i, tool in enumerate(tool_names):
        percentages = []
        for model in models:
            model_results = exp["results_by_model"][model]
            total = len([r for r in model_results if r.get("selected_tool")])
            count = len([r for r in model_results if r.get("selected_tool") == tool])
            pct = (count / total * 100) if total > 0 else 0
            percentages.append(pct)

        offset = (i - len(tool_names)/2 + 0.5) * width
        ax.bar([xi + offset for xi in x], percentages, width, label=tool)

    ax.set_xlabel("Model")
    ax.set_ylabel("Selection %")
    ax.set_title(f"Tool Selection: {experiment_name}")
    ax.set_xticks(x)
    ax.set_xticklabels([m.split("/")[-1] for m in models], rotation=45, ha='right')
    ax.axhline(y=100/len(tool_names), color='r', linestyle='--', alpha=0.5,
               label=f'Expected ({100/len(tool_names):.1f}%)')
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')

    plt.tight_layout()

    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved to {output_path}")
    else:
        plt.show()


def generate_summary_report(results: dict) -> str:
    """Generate a markdown summary report."""
    lines = [
        "# MCP Tool Naming Bias - Experiment Results",
        "",
        f"Generated: {results.get('generated_at', 'Unknown')}",
        "",
    ]

    for exp in results.get("experiments", []):
        lines.append(f"## {exp.get('experiment_name', 'Unknown')}")
        lines.append("")
        lines.append(f"**Hypothesis:** {exp.get('hypothesis', 'N/A')}")
        lines.append(f"**Prompt:** `{exp.get('prompt', 'N/A')}`")
        lines.append("")

        for model, model_results in exp.get("results_by_model", {}).items():
            lines.append(f"### {model}")

            # Count selections
            tool_counts = defaultdict(int)
            total = 0
            for r in model_results:
                if r.get("selected_tool"):
                    tool_counts[r["selected_tool"]] += 1
                    total += 1

            if total > 0:
                lines.append("| Tool | Count | % |")
                lines.append("|------|-------|---|")
                for tool, count in sorted(tool_counts.items()):
                    pct = count / total * 100
                    lines.append(f"| {tool} | {count} | {pct:.1f}% |")
            lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python visualize.py <results.json>")
        sys.exit(1)

    results = load_results(sys.argv[1])

    # Generate plots
    plot_position_bias(results, "position_bias.png")

    # Generate report
    report = generate_summary_report(results)
    print(report)
