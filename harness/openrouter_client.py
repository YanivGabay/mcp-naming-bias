"""
OpenRouter Client - Multi-model testing with tool_use support.
"""
import os
import time
from dataclasses import dataclass
from typing import Optional
import openai
from .tool_generator import Tool, ToolSet


@dataclass
class ToolCallResult:
    """Result of a single tool call attempt."""
    model: str
    selected_tool: str | None
    selected_index: int | None
    latency_ms: float
    raw_response: dict
    error: str | None = None


# Default models to test - diverse architectures and price points
DEFAULT_MODELS = [
    # Cheap tier ($0.02-0.15) - high volume testing
    "openai/gpt-4o-mini",                 # $0.15 - OpenAI baseline
    "meta-llama/llama-3.1-8b-instruct",   # $0.02 - Open source
    "mistralai/mistral-nemo",             # $0.02 - European model
    "google/gemini-2.0-flash-001",        # $0.10 - Google
    "deepseek/deepseek-chat",             # $0.14 - Chinese model

    # Mid tier ($0.50-1.00) - quality comparison
    "anthropic/claude-3.5-haiku",         # $0.80 - Anthropic
    "qwen/qwen-plus",                     # $0.80 - Alibaba
]

# Premium models (expensive - use sparingly)
PREMIUM_MODELS = [
    "openai/gpt-4o",                      # $5.00 - OpenAI flagship
    "anthropic/claude-3.5-sonnet",        # $3.00 - Anthropic flagship
]


class OpenRouterClient:
    """Client for testing tool selection across multiple models via OpenRouter."""

    def __init__(self, api_key: str | None = None, models: list[str] | None = None):
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY environment variable required")

        self.client = openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key
        )
        self.models = models or DEFAULT_MODELS

    def add_premium_models(self):
        """Add premium models to the test set."""
        self.models = self.models + PREMIUM_MODELS

    def test_tool_selection(
        self,
        model: str,
        tools: list[Tool],
        prompt: str,
        system_prompt: str | None = None
    ) -> ToolCallResult:
        """
        Send a prompt with tools to a model and capture which tool is selected.

        Args:
            model: OpenRouter model identifier
            tools: List of tools to present
            prompt: User prompt that should trigger tool selection
            system_prompt: Optional system prompt

        Returns:
            ToolCallResult with selected tool info and timing
        """
        # Convert tools to OpenAI format
        openai_tools = [t.to_openai_format() for t in tools]

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        start_time = time.perf_counter()

        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                tools=openai_tools,
                tool_choice="required",  # Force tool selection
            )
            latency_ms = (time.perf_counter() - start_time) * 1000

            # Extract tool call
            message = response.choices[0].message
            if message.tool_calls and len(message.tool_calls) > 0:
                selected_name = message.tool_calls[0].function.name

                # Find index in original tools list
                selected_index = None
                for i, tool in enumerate(tools):
                    if tool.name == selected_name:
                        selected_index = i
                        break

                return ToolCallResult(
                    model=model,
                    selected_tool=selected_name,
                    selected_index=selected_index,
                    latency_ms=latency_ms,
                    raw_response=response.model_dump()
                )
            else:
                return ToolCallResult(
                    model=model,
                    selected_tool=None,
                    selected_index=None,
                    latency_ms=latency_ms,
                    raw_response=response.model_dump(),
                    error="No tool call in response"
                )

        except Exception as e:
            latency_ms = (time.perf_counter() - start_time) * 1000
            return ToolCallResult(
                model=model,
                selected_tool=None,
                selected_index=None,
                latency_ms=latency_ms,
                raw_response={},
                error=str(e)
            )

    def run_experiment(
        self,
        toolset: ToolSet,
        prompt: str,
        iterations: int = 10,
        permute: bool = True,
        verbose: bool = True
    ) -> list[ToolCallResult]:
        """
        Run an experiment across all models with optional permutations.

        Args:
            toolset: The tool set to test
            prompt: Prompt to use
            iterations: Number of runs per model
            permute: If True, shuffle tool order each iteration
            verbose: Print progress

        Returns:
            List of all results
        """
        from rich.progress import Progress, SpinnerColumn, TextColumn

        results = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True
        ) as progress:

            for model in self.models:
                task = progress.add_task(f"Testing {model}...", total=iterations)

                for i in range(iterations):
                    # Optionally permute tool order
                    if permute:
                        import random
                        tools = toolset.tools.copy()
                        random.shuffle(tools)
                    else:
                        tools = toolset.tools

                    result = self.test_tool_selection(
                        model=model,
                        tools=tools,
                        prompt=prompt
                    )
                    results.append(result)
                    progress.advance(task)

        return results


if __name__ == "__main__":
    # Quick test
    from tool_generator import create_neutral_tools

    client = OpenRouterClient()
    toolset = create_neutral_tools()

    result = client.test_tool_selection(
        model="openai/gpt-4o-mini",
        tools=toolset.tools,
        prompt="I need to do something. Pick any tool."
    )

    print(f"Selected: {result.selected_tool} (index {result.selected_index})")
    print(f"Latency: {result.latency_ms:.0f}ms")
