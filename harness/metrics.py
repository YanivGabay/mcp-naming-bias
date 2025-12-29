"""
Metrics Collection and Analysis for tool selection experiments.
"""
from dataclasses import dataclass, field
from typing import Optional
from collections import defaultdict
import json
from datetime import datetime
import pandas as pd
from .openrouter_client import ToolCallResult


@dataclass
class ExperimentResult:
    """Results from a single experiment."""
    experiment_name: str
    hypothesis: str
    prompt: str
    iterations_per_model: int
    results_by_model: dict[str, list[ToolCallResult]] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        """Convert to serializable dict."""
        return {
            "experiment_name": self.experiment_name,
            "hypothesis": self.hypothesis,
            "prompt": self.prompt,
            "iterations_per_model": self.iterations_per_model,
            "timestamp": self.timestamp,
            "results_by_model": {
                model: [
                    {
                        "selected_tool": r.selected_tool,
                        "selected_index": r.selected_index,
                        "latency_ms": r.latency_ms,
                        "error": r.error
                    }
                    for r in results
                ]
                for model, results in self.results_by_model.items()
            }
        }


class MetricsCollector:
    """Collect and analyze metrics from tool selection experiments."""

    def __init__(self):
        self.experiments: list[ExperimentResult] = []

    def add_experiment(self, experiment: ExperimentResult):
        self.experiments.append(experiment)

    def analyze_positional_bias(self, results: list[ToolCallResult], num_tools: int) -> dict:
        """
        Analyze if there's positional bias in tool selection.

        Returns:
            Dict with position -> selection count and percentage
        """
        position_counts = defaultdict(int)
        valid_results = [r for r in results if r.selected_index is not None]

        for result in valid_results:
            position_counts[result.selected_index] += 1

        total = len(valid_results)
        expected = total / num_tools if num_tools > 0 else 0

        analysis = {
            "total_valid": total,
            "expected_per_position": expected,
            "positions": {}
        }

        for pos in range(num_tools):
            count = position_counts[pos]
            pct = (count / total * 100) if total > 0 else 0
            deviation = ((count - expected) / expected * 100) if expected > 0 else 0

            analysis["positions"][pos] = {
                "count": count,
                "percentage": round(pct, 2),
                "deviation_from_expected": round(deviation, 2)
            }

        return analysis

    def analyze_tool_selection(self, results: list[ToolCallResult], tools: list) -> dict:
        """
        Analyze selection frequency by tool name.

        Returns:
            Dict with tool_name -> selection stats
        """
        tool_counts = defaultdict(int)
        valid_results = [r for r in results if r.selected_tool is not None]

        for result in valid_results:
            tool_counts[result.selected_tool] += 1

        total = len(valid_results)
        expected = total / len(tools) if len(tools) > 0 else 0

        analysis = {
            "total_valid": total,
            "expected_per_tool": expected,
            "tools": {}
        }

        for tool in tools:
            count = tool_counts[tool.name]
            pct = (count / total * 100) if total > 0 else 0
            deviation = ((count - expected) / expected * 100) if expected > 0 else 0

            analysis["tools"][tool.name] = {
                "count": count,
                "percentage": round(pct, 2),
                "deviation_from_expected": round(deviation, 2)
            }

        return analysis

    def analyze_latency(self, results: list[ToolCallResult]) -> dict:
        """Analyze latency statistics."""
        latencies = [r.latency_ms for r in results if r.error is None]

        if not latencies:
            return {"error": "No valid latencies"}

        return {
            "count": len(latencies),
            "mean_ms": round(sum(latencies) / len(latencies), 2),
            "min_ms": round(min(latencies), 2),
            "max_ms": round(max(latencies), 2),
            "median_ms": round(sorted(latencies)[len(latencies) // 2], 2)
        }

    def to_dataframe(self, results: list[ToolCallResult]) -> pd.DataFrame:
        """Convert results to pandas DataFrame for analysis."""
        data = []
        for r in results:
            data.append({
                "model": r.model,
                "selected_tool": r.selected_tool,
                "selected_index": r.selected_index,
                "latency_ms": r.latency_ms,
                "error": r.error
            })
        return pd.DataFrame(data)

    def generate_report(self, results: list[ToolCallResult], tools: list, experiment_name: str) -> str:
        """Generate a markdown report for an experiment."""
        lines = [
            f"# Experiment: {experiment_name}",
            "",
            f"**Total runs:** {len(results)}",
            f"**Errors:** {sum(1 for r in results if r.error)}",
            "",
        ]

        # Group by model
        by_model = defaultdict(list)
        for r in results:
            by_model[r.model].append(r)

        for model, model_results in by_model.items():
            lines.append(f"## Model: {model}")
            lines.append("")

            # Position analysis
            pos_analysis = self.analyze_positional_bias(model_results, len(tools))
            lines.append("### Position Bias")
            lines.append("| Position | Count | % | Deviation |")
            lines.append("|----------|-------|---|-----------|")
            for pos, stats in pos_analysis["positions"].items():
                lines.append(f"| {pos} | {stats['count']} | {stats['percentage']}% | {stats['deviation_from_expected']:+.1f}% |")
            lines.append("")

            # Tool analysis
            tool_analysis = self.analyze_tool_selection(model_results, tools)
            lines.append("### Tool Selection")
            lines.append("| Tool | Count | % | Deviation |")
            lines.append("|------|-------|---|-----------|")
            for tool_name, stats in tool_analysis["tools"].items():
                lines.append(f"| {tool_name} | {stats['count']} | {stats['percentage']}% | {stats['deviation_from_expected']:+.1f}% |")
            lines.append("")

            # Latency
            lat_analysis = self.analyze_latency(model_results)
            lines.append(f"### Latency")
            lines.append(f"- Mean: {lat_analysis.get('mean_ms', 'N/A')}ms")
            lines.append(f"- Median: {lat_analysis.get('median_ms', 'N/A')}ms")
            lines.append("")

        return "\n".join(lines)

    def save_results(self, filepath: str):
        """Save all experiments to JSON."""
        data = {
            "generated_at": datetime.now().isoformat(),
            "experiments": [exp.to_dict() for exp in self.experiments]
        }
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
