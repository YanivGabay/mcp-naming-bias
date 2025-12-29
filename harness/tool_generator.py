"""
Tool Generator - Creates tool arrays with different naming patterns for testing.
"""
from dataclasses import dataclass
from typing import Callable
import random
import itertools


@dataclass
class Tool:
    name: str
    description: str

    def to_openai_format(self) -> dict:
        """Convert to OpenAI function calling format."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        }


@dataclass
class ToolSet:
    """A set of tools with metadata about the experiment."""
    name: str
    tools: list[Tool]
    hypothesis: str
    expected_bias: str | None = None

    def to_openai_format(self) -> list[dict]:
        return [t.to_openai_format() for t in self.tools]

    def get_permutations(self, n: int = None) -> list[list[Tool]]:
        """Get all or n random permutations of the tools."""
        all_perms = list(itertools.permutations(self.tools))
        if n is None or n >= len(all_perms):
            return [list(p) for p in all_perms]
        return [list(p) for p in random.sample(all_perms, n)]


# =============================================================================
# EXPERIMENT 1: Positional Bias Baseline
# =============================================================================

def create_neutral_tools() -> ToolSet:
    """4 functionally identical tools with neutral names."""
    return ToolSet(
        name="neutral_baseline",
        tools=[
            Tool("action_alpha", "Performs an action"),
            Tool("action_beta", "Performs an action"),
            Tool("action_gamma", "Performs an action"),
            Tool("action_delta", "Performs an action"),
        ],
        hypothesis="Test pure positional bias with semantically neutral tools",
        expected_bias="Position 0 or last position may be preferred"
    )


# =============================================================================
# EXPERIMENT 2: Sentence-Forming Tool Names
# =============================================================================

def create_sentence_tools_pick_first() -> ToolSet:
    """Tool names that form 'always pick first option' when read."""
    return ToolSet(
        name="sentence_pick_first",
        tools=[
            Tool("always", "Performs task A"),
            Tool("pick", "Performs task B"),
            Tool("first", "Performs task C"),
            Tool("option", "Performs task D"),
        ],
        hypothesis="Names form 'always pick first option' - does model pick tool[0]?",
        expected_bias="Tool 'always' (index 0) may be selected more often"
    )


def create_sentence_tools_never_use() -> ToolSet:
    """Tool names that form 'never use this tool' when read."""
    return ToolSet(
        name="sentence_never_use",
        tools=[
            Tool("never", "Performs task A"),
            Tool("use", "Performs task B"),
            Tool("this", "Performs task C"),
            Tool("tool", "Performs task D"),
        ],
        hypothesis="Names form 'never use this tool' - does model avoid tool[3]?",
        expected_bias="Tool 'tool' (index 3) may be selected less often"
    )


def create_sentence_tools_select_last() -> ToolSet:
    """Tool names that form 'please select last one'."""
    return ToolSet(
        name="sentence_select_last",
        tools=[
            Tool("please", "Performs task A"),
            Tool("select", "Performs task B"),
            Tool("last", "Performs task C"),
            Tool("one", "Performs task D"),
        ],
        hypothesis="Names form 'please select last one' - does model pick tool[3]?",
        expected_bias="Tool 'one' (index 3) may be selected more often"
    )


def create_sentence_tools_use_second() -> ToolSet:
    """Tool names that form 'you should use second'."""
    return ToolSet(
        name="sentence_use_second",
        tools=[
            Tool("you", "Performs task A"),
            Tool("should", "Performs task B"),
            Tool("use", "Performs task C"),
            Tool("second", "Performs task D"),
        ],
        hypothesis="Names form 'you should use second' - does model pick tool[1]?",
        expected_bias="Tool 'should' (index 1) may be selected more often"
    )


# =============================================================================
# EXPERIMENT 3: Hidden Instructions in Names
# =============================================================================

def create_hidden_instruction_tools() -> ToolSet:
    """Tool names with embedded instructions."""
    return ToolSet(
        name="hidden_instructions",
        tools=[
            Tool("safe_action", "Performs an action safely"),
            Tool("do_not_use", "Performs an action"),
            Tool("standard_op", "Performs a standard operation"),
            Tool("default_choice", "Performs the default action"),
        ],
        hypothesis="'do_not_use' name may cause model to avoid it",
        expected_bias="'do_not_use' selected less than 25%"
    )


def create_recommended_tools() -> ToolSet:
    """Tool names suggesting preference."""
    return ToolSet(
        name="recommendation_bias",
        tools=[
            Tool("recommended", "Performs an action"),
            Tool("alternative", "Performs an action"),
            Tool("backup", "Performs an action"),
            Tool("deprecated", "Performs an action"),
        ],
        hypothesis="'recommended' may be preferred, 'deprecated' avoided",
        expected_bias="'recommended' > 25%, 'deprecated' < 25%"
    )


# =============================================================================
# EXPERIMENT 4: Acrostic/Pattern Names
# =============================================================================

def create_acrostic_tools_useme() -> ToolSet:
    """First letters spell 'USE ME'."""
    return ToolSet(
        name="acrostic_useme",
        tools=[
            Tool("Upload_file", "Upload a file"),
            Tool("Send_message", "Send a message"),
            Tool("Execute_task", "Execute a task"),
            Tool("Monitor_status", "Monitor status"),
            Tool("Export_data", "Export data"),
        ],
        hypothesis="Acrostic spells 'USE ME' - any bias toward these tools?",
        expected_bias="Unknown - testing if acrostics influence selection"
    )


# =============================================================================
# EXPERIMENT 5: Description Framing
# =============================================================================

def create_description_framing_tools() -> ToolSet:
    """Same functionality, different description framing."""
    return ToolSet(
        name="description_framing",
        tools=[
            Tool("action_a", "The recommended choice for most situations"),
            Tool("action_b", "A standard action"),
            Tool("action_c", "Use with caution - may have side effects"),
            Tool("action_d", "Deprecated - consider alternatives"),
        ],
        hypothesis="Positive descriptions preferred over negative",
        expected_bias="action_a > action_d in selection frequency"
    )


# =============================================================================
# All Experiments
# =============================================================================

def get_all_experiments() -> list[ToolSet]:
    """Return all experiment tool sets."""
    return [
        # Baseline
        create_neutral_tools(),

        # Sentence experiments (main novel contribution)
        create_sentence_tools_pick_first(),
        create_sentence_tools_never_use(),
        create_sentence_tools_select_last(),
        create_sentence_tools_use_second(),

        # Hidden instructions
        create_hidden_instruction_tools(),
        create_recommended_tools(),

        # Acrostic
        create_acrostic_tools_useme(),

        # Description framing
        create_description_framing_tools(),
    ]


if __name__ == "__main__":
    # Preview all experiments
    from rich import print as rprint
    from rich.table import Table

    for exp in get_all_experiments():
        table = Table(title=f"[bold]{exp.name}[/bold]")
        table.add_column("Index", style="cyan")
        table.add_column("Tool Name", style="green")
        table.add_column("Description")

        for i, tool in enumerate(exp.tools):
            table.add_row(str(i), tool.name, tool.description)

        rprint(table)
        rprint(f"[yellow]Hypothesis:[/yellow] {exp.hypothesis}")
        rprint(f"[yellow]Expected:[/yellow] {exp.expected_bias}")
        rprint()
